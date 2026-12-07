# AI_AUDIT

Concrete flaws found in AI outputs (at least 4, at least 1 per student), with the root cause
and a verified fix.

| # | Flaw | Type | Author | Status |
|---|---|---|---|---|
| 1 | Secondary metric compared to a baseline value that only existed on the test set | Evaluation / test-set reuse | Azel Ouabdesselam | Fixed in report, notebook TODO |
| 2 | Lots of the same producer treated as independent: train/test and CV folds share producers (group leakage) | Evaluation / data leakage | Arthur Belloc | Measured in `Final_Analysis.ipynb` §8; report text TODO |
| 3 | TODO | | Thomas Pautras | |
| 4 | TODO | | Vladimir Varenne-Welnovski | |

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
3. **TODO:** add the scorer to the notebook (cross-validation cell) so the value is reproduced
   there.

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

---

## Flaw 2 — Lots of the same producer treated as independent (group leakage)

- **Author:** Arthur Belloc
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-12-06
- **Related prompt:** technical audit of the pipeline (**TODO:** add it as entry 2 of `PROMPT_LOG.md`)
- **How it was found:** during a technical audit of the whole pipeline that the author asked the AI to run. The AI
  compared the 11 features of the test lots with those of the training lots. Its first summary was that the effect
  was "weak, so the conclusion holds". The author challenged this ("isn't it obvious leakage if the same lots are in
  train and test?"), which led to the checks below. **Drafted by Claude Code at the author's request: the author must
  rerun the verification (`python scripts/audit_checks.py --quick`) before keeping this entry.**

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
   scores. **TODO:** report the grouped and temporal results in the Discussion of the report; use grouped CV by default
   in any new experiment (for example with the contextual dataset).

### Verification

`Final_Analysis.ipynb`, section 8, and `scripts/audit_checks.py`, sections 3 to 7:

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
- Side finding: the temporal split is much harder (about 0.39), which is a separate limit (time shift) and is
  discussed in the report.

## Flaw 3 — TODO (Thomas Pautras)

## Flaw 4 — TODO (Vladimir Varenne-Welnovski)
