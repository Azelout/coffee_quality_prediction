# PROMPT_LOG

High-stakes interactions with AI tools (4–6 entries, at least 1 per student).
Each entry shows the bare prompt, the constrained prompt, and how the output was checked.

| # | Topic | Author | Module |
|---|---|---|---|
| 1 | ML problem definition (report, Step 3) | Azel Ouabdesselam | 2. Models and experiments |
| 2 | Remove the robusta lots everywhere and rerun the whole pipeline | Arthur Belloc | 3. Error analysis and robustness |
| 3 | Second dataset: market context (FAOSTAT exports, USDA production) | Thomas Pautras | 4. Business tool and market context |
| 4 | Review of the data preparation pipeline and the baselines | Vladimir Varenne-Welnovski | 1. Data and preprocessing |

---

## Entry 1 — Define the Machine Learning problem (report, Step 3)

- **Author:** Azel Ouabdesselam
- **Module:** 2. Models and experiments
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-11-27
- **Files changed:** `report/neurips_2026.tex` (subsection "Define the Machine Learning Problem")

### Bare prompt

> "We are doing Step 3 of FullProject.pdf, write it."

Risk of the bare prompt: the AI chooses the goal, the features and the metrics alone. It can
pick accuracy on an imbalanced target, or keep the sensory scores, which add up to the target
(leakage).

### Constrained prompt

The AI was told to ask questions before writing. Constraints given (from the project
`CLAUDE.md` and the answers to the questions):

- **Data schema:** 6 numeric production features, 5 categorical features. Target `quality_class`
  in 3 classes (`Presidential` merged into `Exemplary`).
- **Leakage boundaries:** no `total_cup_points`, no sensory scores (they add up to the target);
  the test set (20 %) is used once, for the final model only; models are compared with
  5-fold `StratifiedKFold(shuffle=True, random_state=42)` on the training set.
- **Metric choice:** imbalanced target (78 / 14 / 8 %), so macro F1 is the primary metric,
  not accuracy.
- **Decisions taken by the author:**
  - measurable goal: CV macro F1 ≥ 0.55 (baseline 0.46 ± 0.03);
  - external datasets: optional extension for the end of the project, not part of Step 3;
  - expected output: predicted class + one probability per class;
  - secondary metric: `Commercial` recall (the costliest error for a buyer is a sub-grade lot
    predicted as `Specialty`).

### Output and verification

- LaTeX subsection: question, task, target, feature table, expected output, metrics,
  evaluation protocol.
- Checked against the data: class shares (78.2 / 13.8 / 7.9 %), split sizes (1069 / 268),
  1 lot with `total_cup_points` ≥ 90 (justifies merging `Presidential`).
- Flaw found in the first version: the secondary metric had no cross-validated baseline value
  (see `AI_AUDIT.md`, flaw 1).
- Still to verify in week 3: the claim that `class_weight="balanced"` pushes the predicted
  probabilities toward the rare classes (e.g. with a calibration curve).

---

## Entry 2 — Remove the robusta lots everywhere and rerun the whole pipeline

- **Author:** Arthur Belloc
- **Module:** 3. Error analysis and robustness (the robusta lots were found in `Final_Analysis.ipynb` §8); the change
  touches every module
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-12-09
- **Files changed:** `notebooks/*.ipynb` (code, markdown, outputs), `dataset/coffee_clean.csv`, `app/app.py`,
  `scripts/audit_checks.py`, `report/neurips_2026_human.tex` (numbers and tables), `report/figures/*.pdf`,
  `ai_governance/AI_AUDIT.md` (updates of flaws 1–2), `CLAUDE.md`

### Bare prompt

> "Remove the robustas everywhere, change the .tex and rerun the notebooks." (translated from French)

It came after a first prompt on the app only ("present the tool as a sorting aid, and remove the robusta lots from the
model or at least refuse them in the app"). The AI did it in the app, then pointed out that the app model (arabica
only) was no longer the model of the report. This is why the author asked for the change everywhere.

Risks of the bare prompt:

- remove the 28 lots **before** the split: a new random split, so a new test set mixing lots that were used for
  training in weeks 2–4;
- find the robusta lots with the cupping scores and let these scores reach a model (leakage);
- re-run the experiments and let the final model change silently, or select a model again with the test set;
- rewrite the report text written by the team (graded as "unedited LLM boilerplate") instead of only correcting facts;
- leave the markdown of the notebooks in contradiction with the new outputs (old numbers, old conclusions).

### Constrained prompt

The constraints come from the project `CLAUDE.md` (leakage rules, test set used once, deterministic seeds) and from
the choices below. The AI proposed them and explained them before changing any file; the author kept them.

- **Same split:** split on all 1337 lots as in week 2, then drop the robusta lots from both sets (22 train, 6 test);
  `coffee_clean.csv` keeps the 1309 arabica lots and the `split` column; every notebook, the app and
  `scripts/audit_checks.py` read this column instead of calling `train_test_split` again.
- **No leakage:** the cupping scores are used only to match the lots with the robusta file of the original scrape,
  never as features.
- **Model selection unchanged:** same grids, same nested CV; the test set is evaluated once more, on the same lots
  minus 6 robustas, and this is written in the report (Section 4, "Test set").
- **Report:** only numbers, tables and facts change in `neurips_2026_human.tex`; the team's sentences stay.
- **Notebook text:** every number of the markdown is read again from the new outputs; when a conclusion changes, the
  sentence is rewritten, not only the number.

### Output and verification

- The 1309 remaining lots keep exactly the same side of the split (checked against the previous `coffee_clean.csv`).
- The 4 notebooks run from top to bottom without error; `scripts/audit_checks.py --quick` now gives exactly the
  numbers of `Final_Analysis.ipynb` (same row order everywhere).
- The grid search chooses the same final model (`max_depth=10`, `min_samples_leaf=1`). Nested CV 0.527 ± 0.052 (before
  0.539), baseline 0.442 ± 0.020 (before 0.457), test 0.621 (before 0.634), corrected t-test p ≈ 2.5·10⁻⁴.
- Three conclusions changed and were rewritten: the forest is no longer first of the 17 models (all within the fold
  standard deviation); the grouped test set went from 0.53 to 0.575 (see `AI_AUDIT.md`, flaw 2, update); the forest is
  more precise than the baseline for `Commercial` only up to a recall of about 0.7.
- The app still works (`streamlit.testing.v1.AppTest`); it refuses robusta lots.
- Errors of the AI during this task: in a first draft of the notebook text (not applied), it explained the drop of the
  baseline by "robusta lots that were easy to classify", with no evidence; it was replaced by the verified causes
  (removed lots and new row order). When testing the app, it first reported that the robusta refusal did not work; the
  error was in its own test (form not submitted), not in the app.
- Not done by the AI: the LaTeX file was not compiled (no LaTeX on the machine); to be compiled and read on Overleaf.

## Entry 3 — Second dataset: market context (does quality sell better?)

- **Author:** Thomas Pautras
- **Module:** 4. Business tool and market context
- **Tool:** Claude Code (Claude Opus 5.5)
- **Date:** 2026-12-09
- **Files changed:** `notebooks/Market_Context.ipynb` (new), `scripts/get_market_data.py` (new),
  `dataset/external/faostat_coffee_green_exports.csv` and `usda_psd_coffee_production.csv` (new),
  `report/figures/market_quality_price.pdf` (new), `dataset/external/README.md`, `README.md`, `CLAUDE.md`

### Bare prompt

> "Explore the repo. I need to add another dataset to give context to our data: I was thinking of a coffee sales
> dataset, to see if quality leads to more sales. We may also need a small tool to use our prediction model: I suggest
> a light HTML website." (translated from French)

Risks of the bare prompt: the AI downloads a coffee-shop sales dataset (one row per cup sold) and invents a join with
our lots, although they share no key; it uses the test set or `total_cup_points` as a feature; it presents a
correlation as "quality causes sales"; it rebuilds a prediction tool that already exists.

### Constrained prompt

The AI first explored the repository and answered with questions instead of code:

- it pointed out that `app/app.py` (Streamlit, week 4) already does what the HTML site would do, and that a static
  HTML version would need the 300 trees exported to JavaScript (two versions of the model to keep identical);
- it explained that retail sales data cannot be joined to our lots, and proposed a country-level version of the
  question (FAOSTAT exports: quantity and price per kg).

The author then validated this plan ("go with that"). Constraints from the project `CLAUDE.md` and the decisions:

- **Join key:** country of origin only (+ years 2010–2018); explicit name table for FAOSTAT.
- **Leakage:** country quality computed on the **training lots only**; `total_cup_points` used as a measure for the
  analysis, never as a feature; no change to the final model.
- **Statistics:** Spearman correlation (no normality assumption, very skewed quantities), assumptions stated
  (independent countries, monotone relation), 95 % bootstrap interval, power discussed (10–17 countries).
- **Sources:** public data with a licence (FAOSTAT CC BY 4.0, USDA public domain), small extracts committed,
  extraction script for reproducibility, no new dependency.
- **Demo tool:** keep the Streamlit app (no HTML site).

### Output and verification

- Notebook `Market_Context.ipynb`: quality per country, exports and arabica share, Spearman tests on three sets of
  countries, figure, conclusion and limits.
- Main results: quality is not linked to exported **quantity** (ρ = 0.07, p = 0.79); the link with the export
  **price** is positive (ρ = 0.50 on the 10 mostly-arabica exporters) but not significant; the arabica share explains
  the price much better (ρ = 0.69, p = 0.007).
- Flaw found in the first version: arabica and robusta were mixed on both sides of the join (see `AI_AUDIT.md`,
  flaw 3).
- Checked: every country of the analysis is found in FAOSTAT (`assert` in the notebook); the 28 robusta lots are
  found with the same matching as `Final_Analysis.ipynb`; the Thai lots are arabica (northern regions, Caturra),
  although USDA gives Thailand 0 % arabica.
- Rerun: the notebook was run again from `notebooks/` on 2026-12-10, in a new environment installed from
  `requirements.txt`: same outputs.

## Entry 4 — Review of the data preparation pipeline and the baselines

- **Author:** Vladimir Varenne-Welnovski
- **Module:** 1. Data and preprocessing
- **Tool:** Claude (claude.ai, Claude Opus 5.5), with the author's personal memory and preferences turned on; the answers were checked with Claude in a second chat
- **Date:** 2026-12-10
- **Files changed:** `report/neurips_2026_human.tex` (boxes D4 and B3)

### Bare prompt

> "Here is our classification notebook for data exploration. Give us improvements we could do on the pipeline we used and the baseline models."

`notebooks/Classification.ipynb` was attached. Risks of the bare prompt: the AI reruns the notebook on data it does not have and reports numbers on another dataset; it invents functions; it proposes work that is already done; it gives generic advice.

### Constrained prompt

> "Redo your review with these constraints: 1. After removing the 28 robusta lots, the data has 1309 arabica lots: 1047 train / 262 test. This split is fixed. 2. Already done, do not propose again: grouped CV by producer, tuning C, bootstrap confidence interval on the test score. 3. Only use scikit-learn classes that exist in version 1.9. 4. Only give numbers that come from the notebook outputs (otherwise write "not checked"). List at most 5 improvements, 2 sentences each, ranked by expected effect."

Written after checking the first answer, with the help of a second Claude chat.

### Output and verification

First answer (bare prompt):

- Wrong data: all its numbers were computed on the 1337 lots, robusta included (the robusta file was not attached): 268 test lots instead of 262, baseline macro F1 0.457 instead of 0.442 (`Classification.ipynb`).
- Invented API: `RepeatedStratifiedGroupKFold` does not exist in scikit-learn 1.9.1 (checked in `sklearn.model_selection`).
- Two of its "United States" examples (Chikmagalur, Angola) are robusta lots, already removed.
- Already done: grouped CV (`Final_Analysis.ipynb` §8), tuning C (`Experiments.ipynb` §1), bootstrap interval (`Experiments.ipynb` §10).
- Correct and new: LOT-0162 (region "Mmm") and LOT-0163 (region "Test") are junk entries that are still in `dataset/coffee_clean.csv`; the 6 "United States" lots from Antioquia (Colombia) are all `Exemplary`; altitudes of 442 m (Huila) and 250 m (Kenya) are suspicious.
- The question to the reader at the end comes from the author's personal preferences, not from the prompt.

Second answer (constrained prompt):

- Every number comes from the notebook outputs (missing altitude: 22.4 / 19.3 / 24.7 % per class in train; lot ids), and every class exists in scikit-learn 1.9.1 (`HistGradientBoostingClassifier`, `TargetEncoder`).
- Rule not followed: points 1 and 2 have 3 sentences instead of 2.
- It proposes HistGradientBoosting as a baseline, but `Experiments.ipynb` §2 already tests it (macro F1 0.522): the AI only had `Classification.ipynb`.
- "Campos Altos - Cerrado" and "Cerrado" are a sub-region and a region, not two spellings of the same place.
- No effect was measured ("not checked" for all 5 points).
- To do (team): remove LOT-0162 and LOT-0163; decide how to fix the country of the Antioquia lots.

Boxes D4 and B3 of the report:

- First draft written by Claude from facts checked in `Classification.ipynb` (split: 1047 / 262, 28 robusta lots, 12 altitudes and 31 moisture values set to missing), `Experiments.ipynb` §10 (test classes: 36 / 205 / 21) and the raw CSV (10 "United States" lots, 2 of them robusta); then edited by the author.
- Error found in our own notes: `report/FICHES_REDACTION.md` (box B3) gives the test classes from before the robusta removal (37 / 210 / 21).

---

## Other AI-assisted content

Smaller AI contributions that are not high-stakes prompts, listed so that no AI use is
undisclosed.

| Author | File | What the AI produced |
|---|---|---|
| Azel Ouabdesselam | `ai_governance/*.md` | Structure of the three governance files and first entries, written by Claude Code from the course brief |
| Azel Ouabdesselam | `notebooks/Experiments.ipynb`, `report/neurips_2026.tex` (section 4) | Week 3 (2026-11-27): model comparison notebook and report section written with Claude Code (the project `CLAUDE.md` was added the same day). **Azel: check and complete this line** (which parts were written or changed by hand) |
| Arthur Belloc | `notebooks/Final_Analysis.ipynb`, `app/app.py`, `scripts/audit_checks.py`, `report/rapport_human.tex` (skeleton), `report/FICHES_REDACTION.md`, `docs/AUDIT_ET_PISTES.md` and `TODO.md` (internal), `notebooks/Experiments.ipynb` (SciencePlots style, correction notes) | Week 4 (2026-12-06, commit `bad52e0`, co-authored by Claude Code): error analysis, robustness checks, demo app, audit script and report skeleton, written by Claude Code from the author's requests; flaw 2 comes from this session |
| Arthur Belloc | `report/neurips_2026_human.tex` | Typo, stray-character and list fixes (commits `09b2b9d`, `48f6165`, co-authored by Claude Code); the text itself is written by the team |
| Arthur Belloc | `app/app.py` | 2026-12-09: app turned into a screening tool (tasting priority and "top %" rank instead of a predicted class, robusta lots refused), tested with `AppTest`; first step of entry 2 |
| Arthur Belloc | `report/neurips_2026_human.tex` (sections 6 "From a Model to a Business Tool", 7 "Going Further", 8 "Conclusion", appendix A), `report/neurips_2026.tex`, `report/slides.tex`, `report/slides_short.tex` | 2026-12-10: the last report sections (business tool, contextual data, conclusion, week 1 specification) drafted by Claude Code from the notebooks, in the style of the sections written by the team, then read by the author; Claude Code also rewrote the abstract with the results and corrected 4 points of sections 3--5 (place of the permutation importance, a reference to a removed paragraph, the calibration result, typos); the other sections of the report are written by the team. Claude Code also updated the numbers of its own draft report (`neurips_2026.tex`) and wrote the Beamer slides of the oral defense from the report and the grading rubric |
| Arthur Belloc | `ai_governance/*.md`, `TODO.md`, `report/FICHES_REDACTION.md` | 2026-12-09: rerun of the flaw 2 checks, rows of `CONTRIBUTIONS.md` and module split, entry 2, draft of flaw 4 (for Vladimir to verify), updated numbers of the writing notes, written by Claude Code at the author's request |
| Thomas Pautras | `CLAUDE.md`, `README.md`, `dataset/external/README.md` | Update of the project instructions and documentation after weeks 3–4 and the market extension, written by Claude Code |
| Thomas Pautras | `ai_governance/*.md` | Drafts of entry 3 and flaw 3, written by Claude Code from the session; to be checked by the author |
| Thomas Pautras | `docs/AUDIT_RENDU.md` (internal, not submitted) | Pre-submission audit written by Claude Code: rerun of the 4 notebooks on a clean copy, comparison with the course documents, test of the app, check of the report numbers |
| Thomas Pautras | `notebooks/Classification.ipynb` (download cell), `app/app.py` (`clean`, `ignored_values`), `report/neurips_2026_human.tex` (5 sentences of sections 1–3, one bibliography entry, table spacing), `scripts/audit_checks.py` (docstring) | Fixes proposed by Claude Code after the audit and applied at the author's request (pinned dataset version, text years in uploaded CSV files, factual errors in the report) |
| Vladimir Varenne-Welnovski | `ai_governance/AI_AUDIT.md`, `CONTRIBUTIONS.md`, `PROMPT_LOG.md`, `report/neurips_2026_human.tex` (D4, B3) | 2026-12-10: Claude Code reran `Experiments.ipynb` and `Final_Analysis.ipynb` and compared the flaw 4 numbers with the outputs (all matched), then updated the flaw 4 status; entry 4 and the first draft of boxes D4 and B3 were written by Claude (claude.ai) from the author's prompts and checks, then edited by the author |
