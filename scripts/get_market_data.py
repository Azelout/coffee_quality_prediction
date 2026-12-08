"""Build the two small market files of dataset/external/ from the bulk files of FAOSTAT and USDA.

The bulk files are large, so they are not stored in the repository. Download them once:

    curl -o faostat_trade.zip \
        "https://bulks-faostat.fao.org/production/Trade_CropsLivestock_E_All_Data_(Normalized).zip"
    curl -o psd_coffee.zip "https://apps.fas.usda.gov/psdonline/downloads/psd_coffee_csv.zip"

then run this script from the repository root:

    python scripts/get_market_data.py faostat_trade.zip psd_coffee.zip

Output (years 2005-2018; our lots were graded in 2010-2018):

- faostat_coffee_green_exports.csv: FAOSTAT, domain "Crops and livestock products" (TCL), item
  "Coffee, green" (FAO item code 656), export quantity (tonnes) and export value (1000 USD).
  Licence CC BY 4.0.
- usda_psd_coffee_production.csv: USDA FAS "Production, Supply and Distribution" (PSD), coffee,
  arabica / robusta / total production and green bean exports (1000 bags of 60 kg), by market year.
  Public domain.
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

FAOSTAT_ZIP, USDA_ZIP = sys.argv[1], sys.argv[2]
OUT_DIR = Path(__file__).resolve().parent.parent / "dataset" / "external"
FIRST_YEAR, LAST_YEAR = 2005, 2018

# --- FAOSTAT: exports of green coffee -------------------------------------------------------------
FAOSTAT_CSV = "Trade_CropsLivestock_E_All_Data_(Normalized).csv"
COFFEE_GREEN = 656
FAOSTAT_COLUMNS = ["Area", "Item Code", "Item", "Element", "Year", "Unit", "Value", "Flag"]

# the zip holds 5 files, so we open the data file ourselves (pandas reads a zip only if it holds one file);
# the unzipped file is 2.4 GB: read it by blocks of 500 000 rows and keep only the rows we need
parts = []
with zipfile.ZipFile(FAOSTAT_ZIP) as archive, archive.open(FAOSTAT_CSV) as data:
    for block in pd.read_csv(data, usecols=FAOSTAT_COLUMNS, chunksize=500_000, encoding="utf-8"):
        keep = ((block["Item Code"] == COFFEE_GREEN)
                & block["Element"].isin(["Export quantity", "Export value"])
                & block["Year"].between(FIRST_YEAR, LAST_YEAR))
        parts.append(block[keep])

exports = pd.concat(parts).drop(columns="Item Code").sort_values(["Area", "Element", "Year"])
exports.to_csv(OUT_DIR / "faostat_coffee_green_exports.csv", index=False)
print(f"FAOSTAT: {len(exports)} rows, {exports['Area'].nunique()} areas")

# --- USDA PSD: arabica and robusta production ------------------------------------------------------
USDA_ATTRIBUTES = ["Arabica Production", "Robusta Production", "Production", "Bean Exports"]
psd = pd.read_csv(USDA_ZIP)  # this zip holds a single CSV file, so pandas can read it directly
keep = psd["Attribute_Description"].isin(USDA_ATTRIBUTES) & psd["Market_Year"].between(FIRST_YEAR, LAST_YEAR)
production = psd.loc[keep, ["Country_Name", "Market_Year", "Attribute_Description", "Unit_Description", "Value"]]
production = production.sort_values(["Country_Name", "Attribute_Description", "Market_Year"])
production.to_csv(OUT_DIR / "usda_psd_coffee_production.csv", index=False)
print(f"USDA PSD: {len(production)} rows, {production['Country_Name'].nunique()} countries")
