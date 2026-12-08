# External data

| File | Source | Licence | Used for |
|---|---|---|---|
| `robusta_data_cleaned.csv` | [jldbc/coffee-quality-database](https://github.com/jldbc/coffee-quality-database), `data/robusta_data_cleaned.csv` (CQI scrape, January 2018) | MIT | Finding the 28 robusta lots of our dataset (`Final_Analysis.ipynb` section 8, `scripts/audit_checks.py`). The cupping scores are used only to link the two files, never as features. |
| `faostat_coffee_green_exports.csv` | [FAOSTAT](https://www.fao.org/faostat/en/#data/TCL), domain "Crops and livestock products" (TCL), item "Coffee, green" (code 656), export quantity (t) and export value (1000 USD), 2005–2018, all areas | CC BY 4.0 | Export quantity and price per kg of each country (`Market_Context.ipynb`). Country-level context only, never a model feature. |
| `usda_psd_coffee_production.csv` | [USDA FAS PSD](https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads), coffee: arabica, robusta and total production, bean exports (1000 bags of 60 kg), market years 2005–2018 | Public domain | Arabica share of each country, to control for the species mix in the export price (`Market_Context.ipynb`). |

The two market files are small extracts of large bulk files. `scripts/get_market_data.py` rebuilds them (download
commands in its docstring). Country names: USDA uses the same names as our data; FAOSTAT needs a small table in the
notebook (`China` → "China, mainland", `Taiwan` → "China, Taiwan Province of", `Tanzania` → "United Republic of Tanzania").
