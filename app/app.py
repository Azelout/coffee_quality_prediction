"""Coffee lot screening: a demo of how a roaster or a coffee shop could use our model.

Run from the repository root:
    streamlit run app/app.py

The model is the final model of the report: random forest with class weights, max_depth=10,
min_samples_leaf=1 (chosen by the grid search of Experiments.ipynb, section 10), trained on the
same 1047 arabica training lots (the robusta lots are removed in Classification.ipynb). The 262 test
lots were never seen by this model, so the app uses them as an example of "new lots offered to a buyer".

The app is a screening tool: it ranks lots to say which ones to taste first. It does not give a
quality class, because the predicted class is wrong too often (see the error analysis of the report).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from imblearn.pipeline import Pipeline

DATA = Path(__file__).resolve().parent.parent / "dataset"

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
    # clean file of Classification.ipynb: arabica lots only (the robusta lots are removed there)
    df = pd.read_csv(DATA / "coffee_clean.csv")
    X, y = df[NUM_COLS + CAT_COLS], df["quality_class"]
    # same split as the notebooks: the split column of the file
    is_train = df["split"] == "train"
    X_train, X_test, y_train, y_test = X[is_train], X[~is_train], y[is_train], y[~is_train]
    model = make_model().fit(X_train, y_train)
    # out-of-fold scores of the training lots: the reference to say if a new lot is in the "top 20 %"
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = pd.DataFrame(cross_val_predict(make_model(), X_train, y_train, cv=cv, method="predict_proba"),
                       columns=model.classes_, index=X_train.index)
    return model, X_train, y_train, X_test, y_test, oof


def top_group_stats(oof, y_train, cls):
    # in cross-validation: share of the lots of class `cls` found in the top 20 % of the `cls` score,
    # and share of the lots of this top 20 % that really are of class `cls` (to compare with the base rate)
    top = oof[cls] >= oof[cls].quantile(1 - TOP_SHARE)
    found = (y_train[top] == cls).sum() / (y_train == cls).sum()
    hit_rate = (y_train[top] == cls).mean()
    base_rate = (y_train == cls).mean()
    return found, hit_rate, base_rate


def top_percent(oof_scores, new_scores):
    # 7 = the score is in the top 7 % of the training lots (1 = higher than almost all of them)
    higher_or_equal = np.array([(oof_scores >= s).mean() for s in new_scores])
    return np.clip(np.ceil(100 * higher_or_equal), 1, 100).astype(int)


def score(model, oof, lots):
    # tasting priority of each lot, from the rank of its Exemplary and Commercial scores among the training lots
    proba = pd.DataFrame(model.predict_proba(clean(lots)), columns=model.classes_, index=lots.index)
    result = pd.DataFrame(index=lots.index)
    result["Exemplary potential (top %)"] = top_percent(oof[EXEMPLARY], proba[EXEMPLARY])
    result["Commercial risk (top %)"] = top_percent(oof[COMMERCIAL], proba[COMMERCIAL])
    result["Priority"] = "Normal"
    result.loc[result["Exemplary potential (top %)"] <= 100 * TOP_SHARE, "Priority"] = "Taste first"
    result.loc[result["Commercial risk (top %)"] <= 100 * TOP_SHARE, "Priority"] = "Risk: taste before buying"
    # raw scores, shown only in the details: they are not probabilities (class weights)
    for cls in CLASS_ORDER:
        result[f"{cls.split(' ')[0]} score"] = proba[cls]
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
           "The model ranks arabica lots from production data only, before any tasting. It does not replace tasting.")

model, X_train, y_train, X_test, y_test, oof = load()
ex_found, ex_hit, ex_base = top_group_stats(oof, y_train, EXEMPLARY)
co_found, co_hit, co_base = top_group_stats(oof, y_train, COMMERCIAL)

with st.expander("How to read the results", expanded=True):
    st.markdown(f"""
- **Exemplary potential: top 5 %** = the lot looks more like an `Exemplary` lot (85+ points) than 95 % of the
  {len(X_train)} lots of our data. **Commercial risk** works the same way for `Commercial` lots (below 80 points).
- **Taste first** = Exemplary potential in the top {TOP_SHARE:.0%}. In our cross-validation, {ex_hit:.0%} of these
  lots were really `Exemplary` (average: {ex_base:.0%}), and this group held {ex_found:.0%} of all `Exemplary` lots.
- **Risk: taste before buying** = Commercial risk in the top {TOP_SHARE:.0%}. {co_hit:.0%} of these lots were really
  `Commercial` (average: {co_base:.0%}). The other lots of this group were mostly fine: it is a warning, not a verdict.
- **Normal** = nothing special: most of these lots are `Specialty` (80-84 points).
- The model only knows **arabica** lots graded by the CQI in **2010-2018**. Its errors are frequent near the class
  limits (a lot at 84.8 points can be ranked like a lot at 85.2). Use the ranking to choose which samples to taste,
  never to buy without tasting.
""")

tab_one, tab_list = st.tabs(["Score one lot", "Rank a list of lots"])

with tab_one:
    countries = sorted(X_train["country_of_origin"].dropna().unique())
    with st.form("lot"):
        col1, col2, col3 = st.columns(3)
        species = col3.selectbox("Species", ["Arabica", "Robusta"])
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
        submitted = st.form_submit_button("Rank this lot")

    if submitted and species == "Robusta":
        st.error("This model only ranks arabica lots. Robusta is graded with another cupping form (Fine Robusta), "
                 "so its points cannot be compared with arabica points, and the model has no robusta lots to learn from.")
    elif submitted:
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

        st.subheader(f"Priority: {result['Priority']}")
        m1, m2 = st.columns(2)
        m1.metric("Exemplary potential", f"top {result['Exemplary potential (top %)']} %")
        m2.metric("Commercial risk", f"top {result['Commercial risk (top %)']} %")
        for message in warnings_for(lot.iloc[0], X_train):
            st.warning(message)
        with st.expander("Raw model scores (not probabilities)"):
            st.write(result[["Commercial score", "Specialty score", "Exemplary score"]].to_frame().T)

with tab_list:
    st.markdown("Upload a CSV file with one row per lot and the columns "
                f"`{', '.join(NUM_COLS + CAT_COLS)}`, or use our example. "
                "Add a `species` column if the list may contain robusta lots: they are removed.")
    source = st.radio("Lots to rank",
                      [f"Example: the {len(X_test)} arabica test lots (never seen by the model)", "Upload a CSV file"])
    use_example = source.startswith("Example")

    lots = None
    if use_example:
        lots = X_test
    else:
        uploaded = st.file_uploader("CSV file of the lots offered", type="csv")
        if uploaded is not None:
            lots = pd.read_csv(uploaded)
            if "species" in lots.columns:
                is_robusta = lots["species"].astype("string").str.lower().str.contains("robusta", na=False)
                if is_robusta.any():
                    st.warning(f"{is_robusta.sum()} robusta lots removed: the model only ranks arabica lots.")
                lots = lots[~is_robusta]
            else:
                st.info("No `species` column: all lots are treated as arabica. Remove the robusta lots from the file.")

    if lots is not None:
        missing = [c for c in NUM_COLS + CAT_COLS if c not in lots.columns]
        if missing:
            st.error(f"Missing columns: {', '.join(missing)}")
        else:
            ranking = score(model, oof, lots[NUM_COLS + CAT_COLS])
            ranking.insert(0, "Country", lots["country_of_origin"])
            ranking["Ignored values"] = ignored_values(lots[NUM_COLS + CAT_COLS])
            ranking = ranking.sort_values("Exemplary score", ascending=False)
            n_first = (ranking["Priority"] == "Taste first").sum()
            n_risk = (ranking["Priority"] == "Risk: taste before buying").sum()
            st.markdown(f"**{len(ranking)} lots**, from the highest to the lowest Exemplary potential. "
                        f"**{n_first}** to taste first, **{n_risk}** with a Commercial risk.")
            n_ignored = (ranking["Ignored values"] != "").sum()
            if n_ignored:
                st.warning(f"{n_ignored} lots have values the model cannot use (see the column `Ignored values`): "
                           "text instead of a number, altitude above 2800 m, or moisture outside 5-15 % "
                           "(write 11 for 11 %, not 0.11). They are treated as missing.")

            # the raw scores are only used to sort: they are not probabilities, so they are not shown
            ranking = ranking.drop(columns=["Commercial score", "Specialty score", "Exemplary score"])

            if use_example and st.checkbox("Show the real class (demo only: a buyer would not know it)"):
                ranking["Real class"] = y_test.loc[ranking.index]
                first = ranking[ranking["Priority"] == "Taste first"]
                found = (first["Real class"] == EXEMPLARY).sum()
                st.info(f"The {n_first} lots to taste first contain {found} of the "
                        f"{(y_test == EXEMPLARY).sum()} Exemplary lots of this list "
                        f"(tasting {n_first} lots at random: about "
                        f"{n_first * (y_test == EXEMPLARY).mean():.0f}).")

            st.dataframe(ranking, hide_index=True)
            st.download_button("Download the ranking (CSV)", ranking.to_csv(index=False), "ranking.csv", "text/csv")
