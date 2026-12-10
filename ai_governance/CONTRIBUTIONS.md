# CONTRIBUTIONS

The pipeline is split into 4 modules, with 1 owner per student. Each owner must be able to
explain every function, hyperparameter and library call of their module in the oral defense,
and writes the report sections of their module. "Built by" says who wrote the code first (git history below);
the owner is the student who answers for the module from now on.

## Ownership matrix

| Module | Owner | Content | Files | Report sections | Built by |
|---|---|---|---|---|---|
| 1. Data and preprocessing | Vladimir Varenne-Welnovski | Download (pinned version), cleaning rules (altitude, moisture, `harvest_year`), removal of the 28 robusta lots, train/test split, exploration on the training set, preprocessing pipeline, baselines (dummy, logistic regression) | `notebooks/Classification.ipynb`, `dataset/` (`coffee_clean.csv`, `external/robusta_data_cleaned.csv`) | Dataset (D1–D4), problem definition (P1–P5), baseline (B1–B4) | Azel (week 2), Arthur (robusta removal) |
| 2. Models and experiments | Azel Ouabdesselam | Grid search of the baseline, trees, forests, boosting, SVM, k-NN, SMOTE, feature selection (filter / wrapper / embedded), bagging / voting / stacking, nested CV, corrected t-test, final model and test set, permutation importance | `notebooks/Experiments.ipynb` | Experiments (E1–E8) | Azel (week 3) |
| 3. Error analysis and robustness | Arthur Belloc | Errors near the class boundaries, errors by country, missing values as a shortcut, calibration, `Commercial` threshold, rare origins, grouped / temporal validation, seed sensitivity | `notebooks/Final_Analysis.ipynb` (sections 1–5, 7–8), `scripts/audit_checks.py` | Error analysis (A0–A5), discussion (X1–X3) | Arthur (week 4) |
| 4. Business tool and market context | Thomas Pautras | Gain curves (which lots to taste first), demo app (tasting priority, "top %" rank, input checks, robusta refused), market data (FAOSTAT, USDA) and country-level analysis | `notebooks/Final_Analysis.ipynb` (section 6), `app/app.py`, `notebooks/Market_Context.ipynb`, `scripts/get_market_data.py`, `dataset/external/` (market extracts) | Business tool (M1–M5), contextual data (G1–G2) | Arthur (app, gain curves), Thomas (market context, app input checks) |

Shared by the 4 students: abstract, introduction (I1–I4), future work and AI statement (X4–X5), conclusion (C1),
appendix (S0), slides.

## Governance entries per student

| Student | PROMPT_LOG entries | AI_AUDIT entries |
|---|---|---|
| Arthur Belloc | 1 (entry 2) | 1 (flaw 2) |
| Azel Ouabdesselam | 1 (entry 1) | 1 (flaw 1) |
| Thomas Pautras | 1 (entry 3) | 1 (flaw 3) |
| Vladimir Varenne-Welnovski | TODO (entry 4, task described in `PROMPT_LOG.md`) | 1 (flaw 4: verification and write-up; found by Arthur) — verification to rerun |
