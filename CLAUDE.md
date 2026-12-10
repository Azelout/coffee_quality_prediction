# CLAUDE.md

ESILV A4 Machine Learning group project (ML-2026, instructor Nédra Mellouli): predict the
**quality class of a coffee lot** from its production data. Source documents are in `docs/`:
`FullProject.pdf` (project steps and milestones), `PROJECT BRIEF  GOVERNANCE POLICY.pdf`
(AI-use rules and grading), and a feature-selection review paper (Cheng 2024) used as a reference.

**All deliverables (code comments, notebooks, report, governance files) must be in English.**

## AI governance — read this first

This course grades *how the team constrains and audits AI*, not only the model. Claude is an
"engineering accelerator, not an autonomous data scientist". Consequences for how you work here:

- **Every substantial piece of code or prose you produce must be loggable.** Undisclosed AI use
  costs −4 pts. When you write or rewrite a non-trivial block, end your reply with a short
  summary the user can paste into `PROMPT_LOG.md` (what was asked, which constraints were given,
  what you produced). Do not edit the governance files unless asked.
- **Be explicit about your own mistakes.** `AI_AUDIT.md` needs ≥ 4 real flaws caught in AI output
  (≥ 1 per student); "the AI made zero errors" scores 0/5. If you notice an error in something you
  produced earlier, say so plainly, explain the root cause, and propose the verified fix.
- **Prefer small, explainable changes.** Each student must explain every function,
  hyperparameter and library call of their module in a 3-minute oral defense. Avoid clever
  one-liners, unnecessary abstractions, and bulk code dumps. Keep the notebook's simple style.
- **State statistical assumptions.** When proposing a test or metric, name the assumptions
  (normality, variance homogeneity, independence…), how to check them, and the fallback test.
- **Never invent APIs.** Check library behaviour against the pinned versions in
  `requirements.txt` (use Context7 docs) — hallucinated APIs are graded as failures.

## Data leakage rules (hard constraints)

Uncaught leakage caps the technical grade at 10/20.

- Split train/test **before** any fitted transformation. Scalers, imputers, encoders, SMOTE,
  feature selectors must live **inside** an sklearn/imblearn `Pipeline` so they are refit per CV fold.
- Resampling (SMOTE etc.) must use `imblearn.pipeline.Pipeline`, never be applied before the split.
- EDA and feature-selection decisions use the **training set only**.
- The test set (20 %) is used **once**, for the final model. Compare models with
  5-fold `StratifiedKFold(shuffle=True, random_state=42)` on the training set.
- Never use `total_cup_points` as a feature (the target is derived from it), and the 10 sensory
  scores sum to it (`USE_SENSORY_FEATURES = False` by default — production-only prediction).
- Feature selection (filter / wrapper / embedded, cf. Cheng 2024) must also be a pipeline step
  evaluated inside CV, not run once on the full data.

## Problem definition (current state)

- **Task:** 3-class classification of `quality_class`:
  `Commercial / Sub-Grade (<80)`, `Specialty (80-84)`, `Exemplary (85+)`
  (`Presidential (90+)` had 1 lot and is merged into `Exemplary`).
- **Imbalance:** ~78 % Specialty, ~14 % Commercial, ~8 % Exemplary → accuracy is misleading.
- **Primary metric:** macro F1. Also report balanced accuracy and per-class precision/recall.
  Report uncertainty (CV mean ± std, ideally confidence intervals) — required by the rubric.
- **Features:** numeric `harvest_year, grading_year, altitude_mean_meters, moisture_percentage,
  category_one_defects, category_two_defects`; categorical `country_of_origin, region, variety,
  processing_method, color`. Dropped: `lot_id, total_cup_points, farm_name, producer`.
- **Arabica only:** the 28 **robusta** lots (other cupping form) are removed in `Classification.ipynb`, found with
  `dataset/external/robusta_data_cleaned.csv` (country + 4 cupping scores, used only to match). The split is made on all
  1337 lots, then robustas are dropped from both sets → 1047 train / 262 test. `coffee_clean.csv` holds the 1309 arabica
  lots; every notebook, the app and `scripts/audit_checks.py` read its `split` column (file order), not `train_test_split`.
- **Cleaning choices:** altitude > 2800 m → NaN; moisture outside 5–15 % → NaN; `harvest_year`
  parsed to the first 4-digit year. Missingness is informative (more NaN in Exemplary), so the
  pipeline keeps missing indicators and an `"Unknown"` category rather than dropping rows.
- **Preprocessing pipeline:** numeric → median imputation + indicator + `StandardScaler`;
  categorical → constant `"Unknown"` + `OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10)`.
- **Baselines (week 2):** Dummy most-frequent (macro F1 ≈ 0.29) and
  `LogisticRegression(class_weight="balanced")` (CV macro F1 0.442 ± 0.020, test 0.51; 0.46 / 0.52 before the robusta removal).
- **Final model (week 3, `Experiments.ipynb`):** `RandomForestClassifier(n_estimators=300, max_depth=10,
  min_samples_leaf=1, class_weight="balanced", random_state=42)`, chosen by grid search after a 17-model comparison
  with nested CV and a significance test. Nested CV macro F1 0.527 ± 0.052; test 0.621 (seed 42; 0.59–0.63 over 10 seeds, mean 0.61). Re-run once on
  2026-12-09 after the robusta removal (same hyperparameters chosen; the test lots are the same minus 6 robustas).
  The test set has been used: **do not evaluate anything new on it.**
- **Robustness (week 4, `Final_Analysis.ipynb` §8):** CV grouped by producer 0.533 (stratified 0.544); grouped test set
  0.575; temporal test (train ≤ 2015, test 2016–2018) ≈ 0.39 — the main limit.
  New experiments should use grouped CV (`StratifiedGroupKFold`, groups = producer, else farm, else lot).

## Repository layout

```
dataset/        coffee_production_lots.csv + coffee_sensory_evaluations.csv (raw, join on lot_id)
                coffee_clean.csv (written by Classification.ipynb; 1309 arabica lots + the train/test `split` column)
dataset/external/  robusta_data_cleaned.csv (jldbc, finds the 28 robusta lots)
                faostat_coffee_green_exports.csv, usda_psd_coffee_production.csv (market extracts)
                README.md lists source, licence and use of each file
notebooks/      Classification.ipynb   week 2 — EDA, cleaning, preprocessing, baselines
                Experiments.ipynb      week 3 — model comparison, nested CV, final model, test set
                Final_Analysis.ipynb   week 4 — error analysis, calibration, business view, robustness
                Market_Context.ipynb   going further — country quality vs FAOSTAT exports / USDA arabica share
app/app.py      Streamlit screening tool: tasting priority + rank (top %), no predicted class; refuses robusta;
                retrains the final model at startup
scripts/        audit_checks.py (technical audit), get_market_data.py (rebuilds the market extracts)
report/         neurips_2026_human.tex (working report), rapport_human.tex (skeleton), neurips_2026.tex
                (old AI draft, reference only), figures/ (PDF figures written by the notebooks)
ai_governance/  CONTRIBUTIONS.md, PROMPT_LOG.md, AI_AUDIT.md
docs/           course PDFs + AUDIT_ET_PISTES.md (internal audit, French) — tracked in git, not part of the submission
TODO.md         internal task list (French), not part of the submission
requirements.txt pinned dependencies
```

**Demo tool:** the team keeps the Streamlit app (`streamlit run app/app.py`). A static HTML site was considered and
rejected: it would need the forest exported to JavaScript, i.e. a second copy of the model to keep in sync.

**Market context (going further):** retail sales data cannot be joined to our lots (no lot, origin or score), so the
extension works at the **country level**: mean cup score of the arabica training lots vs export quantity and price per
kg (FAOSTAT, 2010–2018), controlled by the arabica share (USDA PSD). Result: no link with quantity; positive but
non-significant link with price; the arabica share explains the price best. These variables are **not** model
features (one value per country, already carried by the country one-hot).

Dataset source: Kaggle `abdurrahmanhakanacar/specialty-coffee-quality-and-sensory-profiles-cqi`
(1337 lots, version 1, licence CC0; a copy of the jldbc CQI scrape of January 2018, MIT). `Classification.ipynb`
downloads version 1 with `kagglehub` into its cache and copies the 2 CSV files to `dataset/`. Never use
`output_dir="./../dataset"` with `force_download=True`: it empties the whole folder, including `dataset/external/`.

## Conventions

- Python venv in `.venv/`.
  Add any new dependency to `requirements.txt` **with a pinned version**.
- Notebooks use **relative paths** (`./../dataset/...`), so they run from `notebooks/`.
- **Deterministic seeds everywhere:** `random_state=42` for splits, CV and models.
- Class order for plots/reports: `CLASS_ORDER = [Commercial, Specialty, Exemplary]`.
- Markdown cells explain each decision in short, plain sentences — keep that tone; the report
  must avoid "unedited LLM boilerplate" and discuss real failure modes with domain reasoning.

## Milestones (4 weeks)

| Week | Milestone | Weight |
|---|---|---|
| 1 | Project definition & dataset (spec doc 2–3 pages) | 15 % |
| 2 | Data preparation & baseline — **done** | 25 % |
| 3 | Model development & experiments, compared to baseline — **done** | 30 % |
| 4 | Final report & oral presentation — analysis done, report and defense **in progress** | 30 % |

## Submission checklist (Moodle `Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski_DS_Project.zip`)

```
requirements.txt            pinned versions
notebooks/ (or src/)        relative paths
report/Report_Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski.pdf  (compiled from report/neurips_2026_human.tex — rename at submission)
ai_governance/
  CONTRIBUTIONS.md          ownership matrix: 4 modules, 1 owner per student
  PROMPT_LOG.md             4–6 high-stakes prompts, ≥ 1 per student, bare → constrained iteration
  AI_AUDIT.md               ≥ 4 caught AI flaws, ≥ 1 per student, root cause + verified fix
```

Missing folders/governance files: −2 pts. A student with no entry in both PROMPT_LOG.md and
AI_AUDIT.md: −2 pts individually. The `ai_governance/` files exist; entries are still missing for some students and
the module matrix of `CONTRIBUTIONS.md` is TODO (see `TODO.md` §2).

Team: Arthur Belloc, Azel Ouabdesselam, Thomas Pautras, Vladimir Varenne-Welnovski.
