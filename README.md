# Coffee quality prediction

Predict the CQI quality class of a green coffee lot (`Commercial` < 80, `Specialty` 80-84, `Exemplary` 85+ points)
from its production data only, before any tasting.

Dataset: https://www.kaggle.com/datasets/abdurrahmanhakanacar/specialty-coffee-quality-and-sensory-profiles-cqi/data

## Setup

Python 3.12 (version in `.python-version`; the notebooks were run with Python 3.12.15).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Contents

| Path | Content |
|---|---|
| `notebooks/Classification.ipynb` | Week 2: exploration, cleaning, preprocessing pipeline, baselines (writes `dataset/coffee_clean.csv`) |
| `notebooks/Experiments.ipynb` | Week 3: model comparison with nested cross-validation, significance test, final model, test set |
| `notebooks/Final_Analysis.ipynb` | Week 4: error analysis, calibration, decision threshold, business view (which lots to taste first) |
| `notebooks/Market_Context.ipynb` | Going further: market context. Do the countries with better CQI lots export more, or at a higher price? (FAOSTAT exports + USDA production) |
| `scripts/audit_checks.py` | Technical checks of the pipeline (labels, data quality, shared producers, grouped and temporal validation, seeds): `python scripts/audit_checks.py --quick` |
| `scripts/get_market_data.py` | Rebuilds the two market extracts of `dataset/external/` from the FAOSTAT and USDA bulk files |
| `app/app.py` | Demo app for roasters and coffee shops: rank arabica lots to choose which samples to taste first (robusta lots are refused) |
| `report/` | Final report (NeurIPS 2026 template); the figures are produced by the notebooks |
| `ai_governance/` | Contributions, prompt log and AI audit |

Run the notebooks from the `notebooks/` folder, in the order above (they use relative paths).
`Market_Context.ipynb` only needs `dataset/coffee_clean.csv` and the files of `dataset/external/`.
Figures use the [SciencePlots](https://github.com/garrettj403/SciencePlots) `science` style (`no-latex` option,
so no LaTeX installation is needed).

## Demo app

```bash
streamlit run app/app.py
```

The app uses the final model of the report (random forest, trained on the 1047 arabica training lots). The example list
is the 262 test lots, which the model never saw. The 28 robusta lots of the raw data are removed in `Classification.ipynb`.
