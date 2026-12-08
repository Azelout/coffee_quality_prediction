# PROMPT_LOG

High-stakes interactions with AI tools (4–6 entries, at least 1 per student).
Each entry shows the bare prompt, the constrained prompt, and how the output was checked.

| # | Topic | Author | Module |
|---|---|---|---|
| 1 | ML problem definition (report, Step 3) | Azel Ouabdesselam | TODO |
| 2 | TODO | Arthur Belloc | TODO |
| 3 | Second dataset: market context (FAOSTAT exports, USDA production) | Thomas Pautras | TODO |
| 4 | TODO | Vladimir Varenne-Welnovski | TODO |

---

## Entry 1 — Define the Machine Learning problem (report, Step 3)

- **Author:** Azel Ouabdesselam
- **Module:** TODO (same name as in `CONTRIBUTIONS.md`)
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

## Entry 2 — TODO (Arthur Belloc)

## Entry 3 — Second dataset: market context (does quality sell better?)

- **Author:** Thomas Pautras
- **Module:** TODO (same name as in `CONTRIBUTIONS.md`)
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
- **TODO (author):** rerun the notebook from `notebooks/` and check the numbers; be ready to explain the bootstrap
  interval and why the country is the only possible join key.

## Entry 4 — TODO (Vladimir Varenne-Welnovski)

---

## Other AI-assisted content

Smaller AI contributions that are not high-stakes prompts, listed so that no AI use is
undisclosed.

| Author | File | What the AI produced |
|---|---|---|
| Azel Ouabdesselam | `ai_governance/*.md` | Structure of the three governance files and first entries, written by Claude Code from the course brief |
| Thomas Pautras | `CLAUDE.md`, `README.md`, `dataset/external/README.md` | Update of the project instructions and documentation after weeks 3–4 and the market extension, written by Claude Code |
| Thomas Pautras | `ai_governance/*.md` | Drafts of entry 3 and flaw 3, written by Claude Code from the session; to be checked by the author |
| Thomas Pautras | `docs/AUDIT_RENDU.md` (internal, not submitted) | Pre-submission audit written by Claude Code: rerun of the 4 notebooks on a clean copy, comparison with the course documents, test of the app, check of the report numbers |
| Thomas Pautras | `notebooks/Classification.ipynb` (download cell), `app/app.py` (`clean`, `ignored_values`), `report/neurips_2026_human.tex` (5 sentences of sections 1–3, one bibliography entry, table spacing), `scripts/audit_checks.py` (docstring) | Fixes proposed by Claude Code after the audit and applied at the author's request (pinned dataset version, text years in uploaded CSV files, factual errors in the report) |
