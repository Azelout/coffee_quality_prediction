# AI_AUDIT

Concrete flaws found in AI outputs (at least 4, at least 1 per student), with the root cause
and a verified fix.

| # | Flaw | Type | Author | Status |
|---|---|---|---|---|
| 1 | Secondary metric compared to a baseline value that only existed on the test set | Evaluation / test-set reuse | Azel Ouabdesselam | Fixed (report and notebook) |
| 2 | Lots of the same producer treated as independent: train/test and CV folds share producers (group leakage) | Evaluation / data leakage | Arthur Belloc | Measured in `Final_Analysis.ipynb`|
| 3 | Country quality compared with export prices without separating arabica and robusta (both sides of the join) | Data integration / confounding | Thomas Pautras | Fixed in `Market_Context.ipynb`|
| 4 | Trade-off of the final model analysed on another model (deepest forest) and at one decision threshold only | Evaluation / wrong model analysed | Vladimir Varenne-Welnovski (verification and write-up; found by Arthur Belloc) | Fixed in `Final_Analysis.ipynb`|

---

## Flaw 1 — Secondary metric without a cross-validated baseline value

- **Author:** Azel Ouabdesselam
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-11-27
- **Related prompt:** `PROMPT_LOG.md`, entry 1
- **How it was found:** during the AI's own review of its Step 3 text, before the governance
  files were written. **The author must check this entry and rerun the verification below
  before keeping it.**

### What the AI produced

In the report (Step 3, evaluation criteria), the AI wrote:

> "A model that improves macro F1 but lowers this recall compared to the baseline will be
> discussed as a trade-off, not accepted automatically."

### Why it is wrong

The notebook only computes `Commercial` recall on the **test set** (0.78, in
`classification_report`). The cross-validation `SCORING` dict has macro F1, balanced accuracy
and accuracy, but no per-class recall. So the only baseline value available was a test-set
number. Comparing week-3 models to it means using the test set for model selection, which is
against our protocol (test set used once, for the final model).

### Root cause

The AI defined a new metric in the text without checking that the existing code could
measure it in cross-validation. It took the baseline value from the test results shown in
the notebook.

### Fix

1. Add a `Commercial` recall scorer to the cross-validation:

   ```python
   from sklearn.metrics import make_scorer, recall_score

   SCORING = {
       "F1 macro": "f1_macro",
       "Balanced accuracy": "balanced_accuracy",
       "Accuracy": "accuracy",
       "Commercial recall": make_scorer(recall_score, labels=["Commercial / Sub-Grade (<80)"], average="macro"),
   }
   ```

   With one label in `labels`, `average="macro"` returns the recall of that class alone.
2. Write the cross-validated baseline value in the report: `Commercial` recall
   **0.64 ± 0.05** (done in `report/neurips_2026.tex`).
3. Scorer added to the cross-validation cell of `Classification.ipynb` (commit `35546c4`), so the value is
   reproduced there (0.64 ± 0.05).

### Verification

Script run on the training set with the same split call (`train_test_split(..., test_size=0.20,
stratify=y, random_state=42)`), the same pipeline, and `StratifiedKFold(5, shuffle=True,
random_state=42)`:

| Metric (logistic regression baseline) | CV mean ± std | Test |
|---|---|---|
| Macro F1 | 0.457 ± 0.028 (matches the notebook: 0.46 ± 0.03) | 0.52 |
| `Commercial` recall | 0.635 ± 0.049 | 0.78 |

The test value (0.78) is much higher than the CV mean (0.64). Using it as the reference would
have made week-3 models look worse on this metric than they really are.

Side note: when the training rows were taken from the `split` column of `coffee_clean.csv`
(original row order) instead of the output of `train_test_split` (shuffled order), the CV
folds changed and macro F1 became 0.447 ± 0.029. The score moves by about 0.01 just with the
fold assignment, which is smaller than the fold std (0.03).

Update (2026-12-09): the 28 robusta lots are now removed in `Classification.ipynb`, and every notebook uses the
`split` column (original row order). The cross-validated baseline values are now: macro F1 0.442 ± 0.020,
`Commercial` recall 0.594 ± 0.159 (test: 0.51 and 0.78). The fix itself does not change.

---

## Flaw 2 — Lots of the same producer treated as independent (group leakage)

- **Author:** Arthur Belloc
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-12-06
- **Related prompt:** technical audit of the pipeline (week 4), declared in `PROMPT_LOG.md`, "Other AI-assisted content"
  (the exact prompts of this session were not kept)
- **How it was found:** during a technical audit of the whole pipeline that the author asked the AI to run. The AI
  compared the 11 features of the test lots with those of the training lots. Its first summary was that the effect
  was "weak, so the conclusion holds". The author challenged this ("isn't it obvious leakage if the same lots are in
  train and test?"), which led to the checks below. Drafted by Claude Code at the author's request. The numbers of the
  first table were checked again on 2026-12-09 with `python scripts/audit_checks.py --quick` and the saved outputs of
  `Final_Analysis.ipynb` §8 (no difference); the same day the robusta lots were removed, see "Update" at the end.

### What the AI produced

The evaluation protocol of weeks 2 to 4, written with Claude Code (`Classification.ipynb`, `Experiments.ipynb`,
`Final_Analysis.ipynb`):

```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
```

`farm_name` and `producer` were removed as features ("too many different values"), but never used for anything else.
The gap between the test score and the CV score (0.63 against 0.54 for the final forest) was explained as noise of a
small test set.

### Why it is wrong

Both splits treat each lot as an independent row. But a producer often sends several lots of the same harvest, with
very similar (sometimes identical) production data:

- 887 groups (producer, else farm) for 1337 lots;
- 111 of the 268 test lots (41 %) have a producer or farm that is also in the training set;
- 28 test lots have exactly the same 11 features as a training lot. They are **not** copies of the same lot (no pair
  has the same cup score; mean difference 1.45 points), but different lots of the same producer and the same year
  (23 of the 38 pairs have the same producer, 6 have an unknown producer).

So the test set is not independent of the training set: for many test lots, the model has seen a "twin". The scores
are optimistic for the use case of the report (new producers, new or rare origins). The same happens inside the CV
folds.

### Root cause

The AI applied the generic recipe for independent rows (stratified random split) without asking on which unit the
model will be used: new lots from known producers, new producers, or future years. It removed `producer` as a feature
but did not consider it as a **group**, and the exploration never checked for duplicated feature vectors. In the
audit, the AI then mixed up two questions: "is the ranking of the models still the same?" (yes) and "is the evaluation
sound?" (no).

### Fix

1. Groups: producer, else farm, else the lot itself (`Final_Analysis.ipynb`, section 8).
2. Cross-validation grouped by producer (`StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`), a grouped
   test set (first fold of a `StratifiedGroupKFold` on all lots), and, for the same reason, a temporal test set
   (train on grading years ≤ 2015, test on 2016–2018).
3. The forest's score depends on the seed, so it is also averaged over 10 seeds.
4. These checks come after the choice of the final model: they do not change it, they measure how much to trust its
   scores. The temporal result (0.39 on 2016--2018) is given in the report (Section 6, "What a company would need");
   any new experiment should use grouped CV by default.

### Verification

`Final_Analysis.ipynb`, section 8 (test set rows, 10 seeds) and `scripts/audit_checks.py`, sections 3 to 7 (the
rest):

| Macro F1 | Baseline (logistic regression) | Final random forest |
|---|---|---|
| Stratified CV (as before) | 0.457 ± 0.028 | 0.541 ± 0.056 |
| CV grouped by producer | 0.422 ± 0.058 | 0.529 ± 0.047 |
| Random test set (week 3 split, 10 seeds for the forest) | 0.515 | 0.613 ± 0.012 |
| Grouped test set (no shared producer, 10 seeds) | 0.502 | 0.528 ± 0.010 |
| Temporal test set (2016–2018, 10 seeds) | 0.329 | 0.387 ± 0.015 |

- On a test set without shared producers, the forest scores like in cross-validation (about 0.53): the "easy" test set
  of week 3 is probably explained in part by the shared producers.
- The forest stays above the baseline in every setting, so the main conclusion of week 3 holds; the gap goes from about
  0.03 (grouped test set, inside the bootstrap intervals) to 0.11 (grouped CV).
- Removing the 28 test lots with a "twin" from the week 3 test set changes the forest's score only from 0.634 to 0.626:
  most of the effect comes from shared producers, not from identical rows.
- The 10-seed test score also depends on the row order: `Final_Analysis.ipynb` keeps the original order (0.613 ±
  0.012), `scripts/audit_checks.py` uses the shuffled order of `train_test_split` (0.624 ± 0.015, min 0.600, max
  0.648). The report should give a range (0.60–0.65), not the single value 0.634 of seed 42.
- Side finding: the temporal split is much harder (about 0.39), which is a separate limit (time shift) and is
  discussed in the report.

### Update (2026-12-09): after the removal of the 28 robusta lots

The robusta lots are now removed in `Classification.ipynb` (same split, 1047 training and 262 test lots), and every
notebook reads the split from `coffee_clean.csv` in the order of the file, so `Final_Analysis.ipynb` and
`scripts/audit_checks.py` give the same values:

| Macro F1 | Baseline (logistic regression) | Final random forest |
|---|---|---|
| Stratified CV | 0.442 ± 0.020 | 0.544 ± 0.042 |
| CV grouped by producer | 0.431 ± 0.033 | 0.533 ± 0.023 |
| Random test set (week 3 split, 10 seeds for the forest) | 0.510 | 0.611 ± 0.011 |
| Grouped test set (no shared producer, 10 seeds) | 0.495 | 0.575 ± 0.005 |
| Temporal test set (2016–2018, 10 seeds) | 0.318 | 0.388 ± 0.015 |

- 108 of the 262 test lots (41 %) still share a producer with the training set, and 28 still have a "twin".
- The grouped test score went from 0.53 to 0.575 only because 2 % of the lots were removed (the grouped folds
  changed). So the first conclusion ("on a test set without shared producers, the forest scores like in CV") was too
  strong: shared producers explain only a part of the high test score, and one test set of about 260 lots is too noisy
  to say how much. The grouped CV (−0.01 for both models) is the more stable measure.
- The fix (grouped CV for new experiments, range of test scores instead of one value) does not change.

## Flaw 3 — Country quality compared with export prices without separating arabica and robusta

- **Author:** Thomas Pautras
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-12-09
- **Related prompt:** `PROMPT_LOG.md`, entry 3
- **How it was found:** the AI's first result looked suspicious: Uganda had one of the best mean cup scores and the lowest
  export price. The AI traced it to the species mix, on both sides of the comparison. Drafted by Claude Code at the
  author's request. `notebooks/Market_Context.ipynb` was run again on 2026-12-10 in a new environment and gives the
  numbers below (except the first row of the table, which is the first version of the analysis, not kept in the notebook).

### What the AI produced

The first version of the market analysis joined, by country:

- the mean `total_cup_points` of **all** training lots of the country;
- the FAOSTAT export price of the item "Coffee, green" (export value / export quantity, 2010–2018);

and computed a Spearman correlation on 18 countries: ρ = 0.21 (p = 0.40), reported to the author as "no clear link
between CQI quality and export price".

### Why it is wrong

The two sides do not measure the same coffee:

- **Price side.** FAOSTAT "Coffee, green" mixes arabica and robusta. Robusta is a cheaper species, so the export price
  of Uganda, Indonesia or Tanzania mostly reflects how much robusta they grow. With the USDA PSD production data, the
  arabica share alone is strongly linked to the export price (ρ = 0.69, p = 0.007, 14 exporters).
- **Quality side.** The mean cup score included the 22 robusta lots of the training set, which are graded with
  another cupping form (known since `Final_Analysis.ipynb` section 8). India's mean was computed on 12 lots of which
  11 are robusta; Uganda's on 28 lots of which 7 are robusta.

So the first correlation compared robusta prices with a mix of arabica and robusta cup scores.

### Root cause

The AI joined the two tables on the only shared key (the country) and checked that every country was found, but did
not check that both tables describe the **same product**. It did not reuse a fact already documented in the project
(the 28 robusta lots), and it read a country-level average as if it described the CQI lots.

### Fix

1. Remove the robusta lots before computing the quality of each country (same matching as `Final_Analysis.ipynb` §8).
2. Add a second external source, USDA PSD (arabica and robusta production per country), and test on three sets of
   countries: all, exporters of at least 1 000 t/year (reliable price), and also at least 80 % arabica.
3. Report the arabica share vs price correlation as the main confounder, and write in the conclusion that a
   country-level correlation says nothing about single lots.

### Verification

`notebooks/Market_Context.ipynb`, sections 1 and 5 (Spearman ρ, p-value, 95 % bootstrap interval):

| Mean cup score vs export price | Countries | ρ | p-value |
|---|---|---|---|
| First version (robusta lots included, all countries) | 18 | 0.21 | 0.40 |
| Robusta lots removed, all countries | 17 | 0.13 [−0.39, 0.60] | 0.63 |
| … exporters ≥ 1 000 t/year | 14 | 0.25 [−0.46, 0.71] | 0.39 |
| … and arabica ≥ 80 % | 10 | 0.50 [−0.26, 0.89] | 0.14 |

- India leaves the analysis (1 arabica training lot left); Uganda's mean goes from 83.5 to 84.0.
- The correlation becomes stronger once the species mix is removed, but it is never significant: the conclusion
  changes from "no link" to "possible positive link, not shown with 10 countries".


## Flaw 4 — Trade-off of the final model analysed on another model and at one threshold only

- **Author:** Vladimir Varenne-Welnovski (verification and write-up)
- **Found by:** Arthur Belloc, during the week 4 analysis (`Final_Analysis.ipynb`, section 5)
- **Tool that produced the flaw:** Claude Code (Claude Opus 5.5), week 3 notebook `Experiments.ipynb`
- **Date:** found 2026-12-06; numbers updated 2026-12-09 (after the robusta lots were removed)
- **Status of this entry:** drafted by Claude Code at Arthur's request from the notebooks. **Vladimir must rerun the
  verification below (run `Experiments.ipynb` section 7 and `Final_Analysis.ipynb` sections 0 and 5) and check every
  number before keeping this entry.**

### What the AI produced

In week 3, section 7 of `Experiments.ipynb` compares the out-of-fold predictions of the baseline and of the random
forest. The forest of this cell is built with the default `max_depth=None` (the value chosen most often by the nested
grid search):

```python
rf_model = make_model(RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=42))
```

From this comparison, the AI wrote in the reading of section 7 and in the conclusion:

> "So the forest is a better *general* classifier, but a buyer who wants to catch every bad lot or every great lot
> would still prefer the baseline."

> "For a buyer who wants to catch every bad lot, the baseline is still useful."

### Why it is wrong

1. **It is not the final model.** In section 10, the grid search refit on the whole training set chooses
   `max_depth=10`, not `None`. Shallower trees with class weights predict the rare classes more often, so the final
   model does not have the same trade-off.
2. **One threshold only.** The comparison uses the default rule (predict the class with the highest score). A buyer
   can flag a lot as `Commercial` as soon as its `Commercial` score is above any threshold; only the precision–recall
   curve compares the two models at every threshold.

Out of fold, on the 1047 training lots (`Commercial` class):

| Model | Recall | Precision |
|---|---|---|
| Baseline (logistic regression) | 0.59 | 0.26 |
| Forest analysed in week 3 (`max_depth=None`) | 0.46 | 0.39 |
| **Final forest (`max_depth=10`)** | **0.62** | **0.35** |

The final model finds slightly more `Commercial` lots than the baseline, with a better precision. Its precision–recall
curve is above the baseline's up to a recall of about 0.7, and the same above. So the sentence "a buyer who wants to
catch every bad lot would still prefer the baseline" is wrong for the model we deliver.

### Root cause

The AI wrote the analysis of section 7 before the final model was chosen (section 10) and did not check it again
afterwards. It used "the hyperparameters chosen most often in the nested CV" as if they were the final ones. It also
drew a conclusion about a trade-off from a single decision threshold.

### Fix

1. `Final_Analysis.ipynb` recreates the final model with the same grid search (an `assert` checks the chosen
   hyperparameters) and analyses **this** model only.
2. Section 5 of `Final_Analysis.ipynb` compares the precision–recall curves of the `Commercial` class and gives the
   threshold for a target recall (for example about 0.27 for a recall of 0.76).
3. The wrong sentences are kept in `Experiments.ipynb` for the history, with a "Correction (week 4)" note under
   each (cells of section 7 and of the conclusion). The report must use the final model only
   (`figures/oof_confusion_final.pdf`, not `oof_confusion.pdf`).

### Verification

- `Experiments.ipynb`, section 7: out-of-fold report of `rf_model` (`Commercial` recall 0.46, precision 0.39).
- `Experiments.ipynb`, section 10: `Hyperparameters chosen on the training set: {'clf__max_depth': 10, 'clf__min_samples_leaf': 1}`.
- `Final_Analysis.ipynb`, first table: final forest `Commercial` recall 0.62, precision 0.35; baseline 0.59 and 0.26.
- `Final_Analysis.ipynb`, section 5: precision–recall curve and threshold table (average precision 0.38 for the forest
  against 0.30 for the baseline; random: 0.14).
