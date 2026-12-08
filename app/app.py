"""Coffee lot screening: a demo of how a roaster or a coffee shop could use our model.

Run from the repository root:
    streamlit run app/app.py

The model is the final model of the report: random forest with class weights, max_depth=10,
min_samples_leaf=1 (chosen by the grid search of Experiments.ipynb, section 10), trained on the
same 1069 training lots. The 268 test lots were never seen by this model, so the app uses them as
an example of "new lots offered to a buyer".
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from imblearn.pipeline import Pipeline

DATA = Path(__file__).resolve().parent.parent / "dataset" / "coffee_clean.csv"

NUM_COLS = ["harvest_year", "grading_year", "altitude_mean_meters", "moisture_percentage",
            "category_one_defects", "category_two_defects"]
CAT_COLS = ["country_of_origin", "region", "variety", "processing_method", "color"]
COMMERCIAL, SPECIALTY, EXEMPLARY = "Commercial / Sub-Grade (<80)", "Specialty (80-84)", "Exemplary (85+)"
CLASS_ORDER = [COMMERCIAL, SPECIALTY, EXEMPLARY]
TOP_SHARE = 0.20  # "taste first" = the 20 % of lots with the highest score


def make_model():
    # same preprocessing as in the notebooks, then the final random forest
    numeric_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
        ("scale", StandardScaler()),
    ])
    categorical_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10, sparse_output=False)),
    ])
    preprocess = ColumnTransformer([("num", numeric_pipe, NUM_COLS), ("cat", categorical_pipe, CAT_COLS)])
    clf = RandomForestClassifier(n_estimators=300, max_depth=10, min_samples_leaf=1,
                                 class_weight="balanced", random_state=42)
    return Pipeline([("preprocess", preprocess), ("clf", clf)])


def clean(lots):
    # same cleaning rules as Classification.ipynb: impossible values become missing
    lots = lots.copy()
    # in an uploaded CSV, harvest_year can be free text ("2017/2018", "TEST"): keep the first 4-digit year
    lots["harvest_year"] = pd.to_numeric(
        lots["harvest_year"].astype("string").str.extract(r"((?:19|20)\d{2})")[0], errors="coerce"
    ).astype(float)
    # other numeric columns: text that is not a number becomes missing (instead of crashing the model)
    for col in NUM_COLS[1:]:
        lots[col] = pd.to_numeric(lots[col], errors="coerce").astype(float)
    lots.loc[lots["altitude_mean_meters"] > 2800, "altitude_mean_meters"] = np.nan
    lots.loc[~lots["moisture_percentage"].between(5, 15), "moisture_percentage"] = np.nan
    return lots


@st.cache_resource
def load():
    df = pd.read_csv(DATA)
    X, y = df[NUM_COLS + CAT_COLS], df["quality_class"]
    # same split as the notebooks, so the model is exactly the final model of the report
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)
    model = make_model().fit(X_train, y_train)
    # out-of-fold scores of the training lots: the reference to say if a new lot is in the "top 20 %"
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = pd.DataFrame(cross_val_predict(make_model(), X_train, y_train, cv=cv, method="predict_proba"),
                       columns=model.classes_)
    return model, X_train, X_test, y_test, oof


def score(model, oof, lots):
    # scores of each class + rank of the Exemplary and Commercial scores among the training lots
    proba = pd.DataFrame(model.predict_proba(clean(lots)), columns=model.classes_, index=lots.index)
    result = pd.DataFrame(index=lots.index)
    result["Predicted class"] = proba[CLASS_ORDER].idxmax(axis=1)
    for cls in CLASS_ORDER:
        result[f"{cls.split(' ')[0]} score"] = proba[cls]
    # share of the training lots with a lower score (0.95 = in the top 5 %)
    result["Exemplary rank"] = [(oof[EXEMPLARY] < s).mean() for s in proba[EXEMPLARY]]
    result["Commercial rank"] = [(oof[COMMERCIAL] < s).mean() for s in proba[COMMERCIAL]]
    result["Advice"] = "Normal priority"
    result.loc[result["Exemplary rank"] >= 1 - TOP_SHARE, "Advice"] = "Taste first (possible great lot)"
    result.loc[result["Commercial rank"] >= 1 - TOP_SHARE, "Advice"] = "Risk: taste before buying"
    return result


def ignored_values(lots):
    # numeric values given in the file but not used by the model after cleaning
    # (text, altitude above 2800 m, moisture outside 5-15 %, e.g. 0.11 instead of 11)
    lost = lots[NUM_COLS].notna() & clean(lots)[NUM_COLS].isna()
    return lost.apply(lambda row: ", ".join(row.index[row]), axis=1)


def warnings_for(lot, X_train):
    # cases where the prediction is less reliable (see the error analysis of the report)
    messages = []
    country_count = (X_train["country_of_origin"] == lot["country_of_origin"]).sum()
    if country_count < 10:
        messages.append(f"Rare or new origin (only {country_count} training lots): the model groups all rare countries "
                        "together, so it judges this lot on altitude, defects and processing only. "
                        "Rare origins were better than average in the CQI data, so the score may be optimistic.")
    if pd.isna(lot["color"]):
        messages.append("Colour unknown: in our data a missing colour mostly means 'graded in 2010-2011', "
                        "and the model uses it as a signal. Fill it in if you can.")
    if pd.isna(lot["altitude_mean_meters"]) or lot["altitude_mean_meters"] > 2800:
        messages.append("Altitude unknown or above 2800 m (treated as missing): altitude is the second most "
                        "important feature, so the prediction is less precise.")
    if lot["grading_year"] > 2018:
        messages.append("Our data stops in 2018: the trees treat later years like 2018.")
    return messages


st.set_page_config(page_title="Coffee lot screening", layout="wide")
st.title("Coffee lot screening")
st.caption("Which green coffee lots should a roaster taste first? A demo of our ML project (ESILV A4). "
           "The model predicts the CQI quality class from production data only, before any tasting.")

model, X_train, X_test, y_test, oof = load()

with st.expander("How to read the results"):
    st.markdown(f"""
- **Scores** are not probabilities: the model was trained with class weights, so it gives too much weight to the
  rare classes. Use them to **rank** lots.
- **Rank** = share of the lots of our data with a lower score. A lot in the top {TOP_SHARE:.0%} of `Exemplary` scores
  is worth tasting first: in our cross-validation, tasting the top {TOP_SHARE:.0%} of lots found about 60 % of the
  `Exemplary` lots, 3 times more than a random choice.
- Expected performance: macro F1 of about 0.54 (cross-validation). The model **sorts** samples; it does not replace tasting.
""")

tab_one, tab_list = st.tabs(["Score one lot", "Rank a list of lots"])

with tab_one:
    countries = sorted(X_train["country_of_origin"].dropna().unique())
    with st.form("lot"):
        col1, col2, col3 = st.columns(3)
        country = col1.selectbox("Country of origin", countries + ["Other / new origin"],
                                 index=countries.index("Ethiopia"))
        region = col1.text_input("Region (optional)")
        variety = col1.selectbox("Variety", ["Unknown"] + sorted(X_train["variety"].dropna().unique()))
        processing = col2.selectbox("Processing method",
                                    ["Unknown"] + sorted(X_train["processing_method"].dropna().unique()))
        color = col2.selectbox("Colour of the green beans", ["Unknown"] + sorted(X_train["color"].dropna().unique()))
        altitude = col2.number_input("Altitude (m, 0 = unknown)", min_value=0, max_value=5000, value=1900, step=50)
        moisture = col3.number_input("Moisture (%)", min_value=0.0, max_value=30.0, value=11.0, step=0.5)
        defects_1 = col3.number_input("Category one defects", min_value=0, max_value=100, value=0)
        defects_2 = col3.number_input("Category two defects", min_value=0, max_value=100, value=2)
        harvest_year = col1.number_input("Harvest year", min_value=2005, max_value=2030, value=2017)
        grading_year = col2.number_input("Grading year", min_value=2010, max_value=2030, value=2018)
        submitted = st.form_submit_button("Predict")

    if submitted:
        lot = pd.DataFrame([{
            "harvest_year": harvest_year, "grading_year": grading_year,
            "altitude_mean_meters": altitude if altitude > 0 else np.nan,
            "moisture_percentage": moisture,
            "category_one_defects": defects_1, "category_two_defects": defects_2,
            "country_of_origin": country if country != "Other / new origin" else "New origin",
            "region": region or np.nan,
            "variety": variety if variety != "Unknown" else np.nan,
            "processing_method": processing if processing != "Unknown" else np.nan,
            "color": color if color != "Unknown" else np.nan,
        }])
        result = score(model, oof, lot).iloc[0]

        st.subheader(f"Predicted class: {result['Predicted class']}")
        st.markdown(f"**Advice:** {result['Advice']}")
        m1, m2, m3 = st.columns(3)
        m1.metric("Exemplary score", f"{result['Exemplary score']:.2f}",
                  f"higher than {result['Exemplary rank']:.0%} of our lots", delta_color="off")
        m2.metric("Specialty score", f"{result['Specialty score']:.2f}")
        m3.metric("Commercial score", f"{result['Commercial score']:.2f}",
                  f"higher than {result['Commercial rank']:.0%} of our lots", delta_color="off")
        for message in warnings_for(lot.iloc[0], X_train):
            st.warning(message)

with tab_list:
    st.markdown("Upload a CSV file with one row per lot and the columns "
                f"`{', '.join(NUM_COLS + CAT_COLS)}`, or use our example.")
    source = st.radio("Lots to rank", ["Example: the 268 test lots (never seen by the model)", "Upload a CSV file"])
    use_example = source.startswith("Example")

    lots = None
    if use_example:
        lots = X_test
    else:
        uploaded = st.file_uploader("CSV file of the lots offered", type="csv")
        if uploaded is not None:
            lots = pd.read_csv(uploaded)

    if lots is not None:
        missing = [c for c in NUM_COLS + CAT_COLS if c not in lots.columns]
        if missing:
            st.error(f"Missing columns: {', '.join(missing)}")
        else:
            ranking = score(model, oof, lots[NUM_COLS + CAT_COLS])
            ranking.insert(0, "Country", lots["country_of_origin"])
            ranking["Ignored values"] = ignored_values(lots[NUM_COLS + CAT_COLS])
            ranking = ranking.sort_values("Exemplary score", ascending=False)
            n_top = int(np.ceil(TOP_SHARE * len(ranking)))
            st.markdown(f"**{len(ranking)} lots**, sorted by `Exemplary` score. "
                        f"Taste first: the {n_top} lots at the top of the list.")
            n_ignored = (ranking["Ignored values"] != "").sum()
            if n_ignored:
                st.warning(f"{n_ignored} lots have values the model cannot use (see the column `Ignored values`): "
                           "text instead of a number, altitude above 2800 m, or moisture outside 5-15 % "
                           "(write 11 for 11 %, not 0.11). They are treated as missing.")

            if use_example and st.checkbox("Show the real class (demo only: a buyer would not know it)"):
                ranking["Real class"] = y_test.loc[ranking.index]
                top = ranking.head(n_top)
                found = (top["Real class"] == EXEMPLARY).sum()
                st.info(f"Tasting the top {n_top} lots ({TOP_SHARE:.0%}) finds {found} of the "
                        f"{(y_test == EXEMPLARY).sum()} Exemplary lots of this list "
                        f"(random choice: about {TOP_SHARE * (y_test == EXEMPLARY).sum():.0f}).")

            st.dataframe(ranking, hide_index=True, column_config={
                "Exemplary score": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f"),
                "Specialty score": st.column_config.NumberColumn(format="%.2f"),
                "Commercial score": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f"),
                "Exemplary rank": st.column_config.NumberColumn(format="%.2f"),
                "Commercial rank": st.column_config.NumberColumn(format="%.2f"),
            })
            st.download_button("Download the ranking (CSV)", ranking.to_csv(index=False), "ranking.csv", "text/csv")
