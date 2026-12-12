# Coffee quality prediction

> **Business question.** Roasters, importers and coffee shops get a lot of green coffee samples at each harvest.
> Each sample has to be roasted and cupped by trained tasters before buying, which costs time and money, so nobody
> can taste everything. **Can the production data of a lot (origin, altitude, processing, defects...) tell a buyer
> which samples to taste first?**

We predict the CQI quality class of a green coffee lot (`Commercial` < 80, `Specialty` 80-84, `Exemplary` 85+ points)
from its production data only, before any tasting. The model does not replace tasting: it gives the order in which
to taste the samples.

Dataset: https://www.kaggle.com/datasets/abdurrahmanhakanacar/specialty-coffee-quality-and-sensory-profiles-cqi/data
(1309 arabica lots graded by the CQI in 2010-2018 are kept, out of 1337).

## Results in short

- **Final model:** random forest with class weights. Macro F1 **0.53 ± 0.05** in nested 5-fold CV (logistic
  regression baseline: 0.44, most-frequent dummy: 0.29), and **0.62** on the test set (baseline: 0.51).
- **For a buyer:** tasting the 20 % of the lots with the highest `Exemplary` score finds about **two thirds** of the
  `Exemplary` lots, against 20 % in a random order.
- **Limits:** many errors close to 80 and 85 points, and the macro F1 drops to about 0.39 when the model is trained on
  lots graded until 2015 and tested on 2016-2018 lots: a real tool would need regular retraining.

Details are in the report (`report/`) and the notebooks. The figures below come from the notebooks.

**17 models compared** (nested CV on the training set). No model goes above 0.55: the limit comes more from the data
than from the algorithm.

![Macro F1 of the 17 models in nested cross-validation](assets/figures/model_comparison.png)

**Test set** (262 lots, used once for the final model). The forest puts fewer `Specialty` lots in the wrong class
than the baseline.

![Confusion matrices of the baseline and of the random forest on the test set](assets/figures/test_confusion.png)

**Tasting order.** Share of the `Exemplary` (left) or `Commercial` (right) lots found after tasting the first x % of
the lots, sorted by the model's score (out-of-fold, training set). The diagonal is a random order.

![Gain curves for the Exemplary and Commercial classes](assets/figures/gain_curves.png)

**What the model uses.** Permutation importance: the country and the altitude are the main signals.

![Permutation importance of the features of the final random forest](assets/figures/permutation_importance.png)

**Market context (going further).** Mean cup score of each country's lots against its export price (FAOSTAT,
2010-2018). The link with the price is positive but not significant; the share of arabica in the production explains
the price better. These data are not used by the model.

![Mean CQI cup score against export price per country](assets/figures/market_quality_price.png)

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
| `assets/` | Images of this README: PNG copies of report figures (`figures/`) and screenshots of the demo app (`app/`) |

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
The app does not show a predicted class (it is wrong too often): it gives a tasting priority and the rank of the lot
among our lots ("Exemplary potential: top 11 %").

**Score one lot.** The buyer enters the production data of a lot. The app gives a priority and warns when the model is
less reliable (here: colour unknown).

![Score one lot: form and result](assets/app/score_one_lot.png)

**Rank a list of lots.** The buyer uploads the lots they received (CSV), or uses the example list. The lots are sorted
from the highest to the lowest `Exemplary` potential, and the ranking can be downloaded. With the real class shown
(demo only), the 50 lots to taste first hold 16 of the 21 `Exemplary` test lots, against about 4 at random.

![Rank a list of lots: the 262 test lots](assets/app/rank_list.png)

**Robusta lots are refused**, because they are graded with another cupping form and the model only knows arabica.

![Robusta lot refused](assets/app/robusta_refused.png)
