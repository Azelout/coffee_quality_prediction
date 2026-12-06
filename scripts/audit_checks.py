"""Checks run during the technical audit (docs/AUDIT_ET_PISTES.md).

Run from the repository root:
    python scripts/audit_checks.py            # all checks (a few minutes)
    python scripts/audit_checks.py --quick    # without the model variants of section 8

The robustness checks used in the report (shared producers, robusta lots, grouped and temporal
splits) are also in notebooks/Final_Analysis.ipynb, section 8. This script adds the other checks
of the audit. Sections 4 and 8 are diagnostics: section 4 looks at the test set again (it does not
change the final model), and section 8 uses a simple 5-fold CV, not a nested one, so its scores are
only indicative.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier,
                              RandomForestRegressor)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import (StratifiedGroupKFold, StratifiedKFold, cross_val_predict, cross_validate,
                                     train_test_split)
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler, TargetEncoder
from imblearn.pipeline import Pipeline

warnings.filterwarnings("ignore")
pd.set_option("display.width", 140)  # print the tables on one line
pd.set_option("display.max_columns", None)

DATA = Path(__file__).resolve().parent.parent / "dataset"
NUM_COLS = ["harvest_year", "grading_year", "altitude_mean_meters", "moisture_percentage",
            "category_one_defects", "category_two_defects"]
CAT_COLS = ["country_of_origin", "region", "variety", "processing_method", "color"]
COMMERCIAL, SPECIALTY, EXEMPLARY = "Commercial / Sub-Grade (<80)", "Specialty (80-84)", "Exemplary (85+)"


def load():
    # clean file of the notebooks + producer, farm and cup scores (for the checks only, never as features)
    production = pd.read_csv(DATA / "coffee_production_lots.csv")
    sensory = pd.read_csv(DATA / "coffee_sensory_evaluations.csv")
    df = pd.read_csv(DATA / "coffee_clean.csv")
    df = df.merge(production[["lot_id", "farm_name", "producer"]], on="lot_id")
    df = df.merge(sensory.drop(columns="quality_class"), on="lot_id")
    # group of a lot: producer, else farm, else the lot itself
    df["group"] = df["producer"].fillna(df["farm_name"]).fillna(df["lot_id"]).str.strip().str.lower()
    return df


def make_preprocess(num_cols=NUM_COLS):
    # same preprocessing as in the notebooks
    numeric_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
        ("scale", StandardScaler()),
    ])
    categorical_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10, sparse_output=False)),
    ])
    return ColumnTransformer([("num", numeric_pipe, num_cols), ("cat", categorical_pipe, CAT_COLS)])


def make_model(clf, num_cols=NUM_COLS):
    return Pipeline([("preprocess", make_preprocess(num_cols)), ("clf", clf)])


def baseline():
    return make_model(LogisticRegression(class_weight="balanced", max_iter=2000))


def forest(seed=42):
    # final model of the report
    return make_model(RandomForestClassifier(n_estimators=300, max_depth=10, min_samples_leaf=1,
                                             class_weight="balanced", random_state=seed, n_jobs=-1))


def features_as_text(X):
    # one string per lot, to find lots with exactly the same 11 features
    return X.astype(object).where(X.notna(), "missing").astype(str).agg(" | ".join, axis=1)


def title(text):
    print(f"\n{'=' * 8} {text}")


def check_labels(df):
    title("1. Labels consistent with the cup score")
    points = df["total_cup_points"]
    expected = np.where(points < 80, COMMERCIAL, np.where(points < 85, SPECIALTY, EXEMPLARY))
    print(f"lots whose class does not match the 80/85 thresholds: {(expected != df['quality_class']).sum()}")


def check_data_quality(df):
    title("2. Data quality")
    robusta = pd.read_csv(DATA / "external" / "robusta_data_cleaned.csv")
    robusta_keys = set(zip(robusta["Country.of.Origin"], robusta["Total.Cup.Points"].round(2),
                           robusta["Fragrance...Aroma"].round(2), robusta["Flavor"].round(2),
                           robusta["Aftertaste"].round(2)))
    lot_keys = zip(df["country_of_origin"], df["total_cup_points"].round(2), df["aroma"].round(2),
                   df["flavor"].round(2), df["aftertaste"].round(2))
    is_robusta = pd.Series([key in robusta_keys for key in lot_keys], index=df.index)
    print(f"robusta lots: {is_robusta.sum()} {df.loc[is_robusta, 'country_of_origin'].value_counts().to_dict()}")
    print(f"  classes: {df.loc[is_robusta, 'quality_class'].value_counts().to_dict()}, "
          f"splits: {df.loc[is_robusta, 'split'].value_counts().to_dict()}")

    us = df[df["country_of_origin"] == "United States"]
    print(f"'United States' lots ({len(us)}), regions: {us['region'].value_counts().to_dict()}")

    raw = pd.read_csv(DATA / "coffee_production_lots.csv")["altitude_mean_meters"]
    print(f"raw altitude: max {raw.max():.0f} m, {(raw > 2800).sum()} lots above 2800 m, "
          f"{(raw == 3280).sum()} lots at exactly 3280 (= 1000 m in feet)")
    print(f"harvest year after grading year: {(df['harvest_year'] > df['grading_year']).sum()} lots")

    train = df[df["split"] == "train"]
    regions = train["region"].fillna("Unknown").value_counts()
    kept = regions[regions >= 10]
    print(f"regions with >= 10 training lots: {len(kept)} of {len(regions)}; "
          f"share of training lots in the 'infrequent' group: {1 - kept.sum() / len(train):.2f}")

    storage = (df["grading_year"] - df["harvest_year"]).clip(-1, 3).rename("grading - harvest (years)")
    print("class share by storage time (confounded with the grading year):")
    print(pd.crosstab(storage, df["quality_class"], normalize="index").round(2))


def check_shared_lots(df, X, X_train, X_test, y_test):
    title("3. Same features or same producer in train and test")
    text = features_as_text(X)
    same_features = text.loc[X_test.index].isin(set(text.loc[X_train.index]))
    shared_group = df.loc[X_test.index, "group"].isin(set(df.loc[X_train.index, "group"]))
    print(f"test lots with the same 11 features as a training lot: {same_features.sum()} / {len(X_test)}")
    print(f"test lots whose producer or farm is in the training set: {shared_group.sum()} ({shared_group.mean():.0%})")

    # are they copies of the same lot? compare the cup scores of each (test, train) pair
    pairs = (df.loc[X_test.index].assign(text=text.loc[X_test.index])
             .merge(df.loc[X_train.index].assign(text=text.loc[X_train.index]), on="text", suffixes=("_test", "_train")))
    same_score = (pairs["total_cup_points_test"] == pairs["total_cup_points_train"]).sum()
    same_class = (pairs["quality_class_test"] == pairs["quality_class_train"]).mean()
    same_producer = (pairs["producer_test"].str.lower() == pairs["producer_train"].str.lower()).sum()
    print(f"  {len(pairs)} (test, train) pairs: same cup score {same_score}, same class {same_class:.0%}, "
          f"same producer {same_producer}, mean score difference "
          f"{(pairs['total_cup_points_test'] - pairs['total_cup_points_train']).abs().mean():.2f} points")
    return same_features


def check_test_without_duplicates(X_train, y_train, X_test, y_test, same_features):
    title("4. Test score without the 28 test lots that have a 'twin' in train (diagnostic)")
    for name, model in [("baseline", baseline()), ("forest", forest())]:
        y_pred = pd.Series(model.fit(X_train, y_train).predict(X_test), index=X_test.index)
        print(f"{name}: all test lots {f1_score(y_test, y_pred, average='macro'):.3f}, "
              f"without them {f1_score(y_test[~same_features], y_pred[~same_features], average='macro'):.3f}")


def check_grouped_cv(df, X_train, y_train):
    title("5. Stratified CV vs CV grouped by producer (training set)")
    stratified = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    grouped = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    for name, model in [("baseline", baseline()), ("forest", forest())]:
        a = cross_validate(model, X_train, y_train, cv=stratified, scoring="f1_macro")["test_score"]
        b = cross_validate(model, X_train, y_train, cv=grouped, groups=df.loc[X_train.index, "group"],
                           scoring="f1_macro")["test_score"]
        print(f"{name}: stratified {a.mean():.3f} ± {a.std():.3f}, grouped {b.mean():.3f} ± {b.std():.3f}")


def check_temporal(df, X, y):
    title("6. Temporal split: train on grading years <= 2015, test on 2016-2018")
    old = df["grading_year"] <= 2015
    print(f"train {old.sum()} lots, test {(~old).sum()} lots, test classes "
          f"{y[~old].value_counts(normalize=True).round(2).to_dict()}")
    no_years = [c for c in NUM_COLS if "year" not in c]
    for name, clf in [("baseline", LogisticRegression(class_weight="balanced", max_iter=2000)),
                      ("forest", RandomForestClassifier(n_estimators=300, max_depth=10, class_weight="balanced",
                                                        random_state=42, n_jobs=-1))]:
        with_years = make_model(clone(clf)).fit(X[old], y[old]).predict(X[~old])
        without_years = make_model(clone(clf), no_years).fit(X[old], y[old]).predict(X[~old])
        print(f"{name}: {f1_score(y[~old], with_years, average='macro'):.3f}, "
              f"without the year features {f1_score(y[~old], without_years, average='macro'):.3f}")


def check_seeds(X_train, y_train, X_test, y_test):
    title("7. Seed sensitivity of the forest on the week 3 test set")
    scores = [f1_score(y_test, forest(seed).fit(X_train, y_train).predict(X_test), average="macro")
              for seed in range(10)]
    print(f"seed 42 (week 3): {f1_score(y_test, forest(42).fit(X_train, y_train).predict(X_test), average='macro'):.3f}")
    print(f"seeds 0-9: mean {np.mean(scores):.3f}, std {np.std(scores):.3f}, min {min(scores):.3f}, max {max(scores):.3f}")


def cut(points, low, high):
    # predicted cup score -> class
    return np.where(points < low, COMMERCIAL, np.where(points < high, SPECIALTY, EXEMPLARY))


def check_model_variants(df, X_train, y_train):
    title("8. Model variants (simple 5-fold CV, indicative only)")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    def cv_f1(model):
        f1 = cross_validate(model, X_train, y_train, cv=cv, scoring="f1_macro")["test_score"]
        return f"{f1.mean():.3f} ± {f1.std():.3f}"

    rf = dict(n_estimators=300, max_depth=10, random_state=42, n_jobs=-1)
    print("forest (reference):", cv_f1(forest()))
    for max_features in [0.3, 0.5]:
        print(f"forest max_features={max_features}:",
              cv_f1(make_model(RandomForestClassifier(class_weight="balanced", max_features=max_features, **rf))))
    print("forest balanced_subsample:", cv_f1(make_model(RandomForestClassifier(class_weight="balanced_subsample", **rf))))
    print("extra trees:", cv_f1(make_model(ExtraTreesClassifier(class_weight="balanced", **rf))))

    # gradient boosting with native categorical features (ordinal codes, rare categories grouped)
    ordinal = ColumnTransformer([
        ("num", "passthrough", NUM_COLS),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
                          ("ordinal", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                                     encoded_missing_value=-1, min_frequency=10))]), CAT_COLS),
    ])
    is_categorical = [False] * len(NUM_COLS) + [True] * len(CAT_COLS)
    hgb = HistGradientBoostingClassifier(categorical_features=is_categorical, class_weight="balanced",
                                         learning_rate=0.05, min_samples_leaf=20, l2_regularization=1.0, random_state=42)
    print("gradient boosting, native categories:", cv_f1(Pipeline([("preprocess", ordinal), ("clf", hgb)])))

    # target encoding of the categories (fitted inside each fold, with its own internal cross-fitting)
    target = ColumnTransformer([
        ("num", Pipeline([("impute", SimpleImputer(strategy="median", add_indicator=True)),
                          ("scale", StandardScaler())]), NUM_COLS),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
                          ("target", TargetEncoder(target_type="multiclass", random_state=42))]), CAT_COLS),
    ])
    print("target encoding + baseline:",
          cv_f1(Pipeline([("preprocess", target), ("clf", LogisticRegression(class_weight="balanced", max_iter=2000))])))
    print("target encoding + forest:",
          cv_f1(Pipeline([("preprocess", clone(target)), ("clf", RandomForestClassifier(class_weight="balanced", **rf))])))

    # ordinal idea: predict the cup score (target only, never a feature), then cut it into classes
    points = df.loc[X_train.index, "total_cup_points"]
    fixed, quantile = [], []
    for train_idx, val_idx in cv.split(X_train, y_train):
        X_fit, y_fit, points_fit = X_train.iloc[train_idx], y_train.iloc[train_idx], points.iloc[train_idx]
        regressor = make_model(RandomForestRegressor(n_estimators=300, min_samples_leaf=5, random_state=42, n_jobs=-1))
        predicted = regressor.fit(X_fit, points_fit).predict(X_train.iloc[val_idx])
        fixed.append(f1_score(y_train.iloc[val_idx], cut(predicted, 80, 85), average="macro"))
        # thresholds learned inside the fold: cut the out-of-fold predictions at the class shares of the training fold
        inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=0).split(X_fit, y_fit)
        inner_predicted = cross_val_predict(clone(regressor), X_fit, points_fit, cv=inner)
        low = np.quantile(inner_predicted, (y_fit == COMMERCIAL).mean())
        high = np.quantile(inner_predicted, 1 - (y_fit == EXEMPLARY).mean())
        quantile.append(f1_score(y_train.iloc[val_idx], cut(predicted, low, high), average="macro"))
    print(f"regression + cut at 80/85: {np.mean(fixed):.3f} ± {np.std(fixed):.3f}")
    print(f"regression + cut at the class shares: {np.mean(quantile):.3f} ± {np.std(quantile):.3f}")


if __name__ == "__main__":
    df = load()
    X, y = df[NUM_COLS + CAT_COLS], df["quality_class"]
    # same split as the notebooks
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)
    assert (df.loc[X_test.index, "split"] == "test").all()

    check_labels(df)
    check_data_quality(df)
    same_features = check_shared_lots(df, X, X_train, X_test, y_test)
    check_test_without_duplicates(X_train, y_train, X_test, y_test, same_features)
    check_grouped_cv(df, X_train, y_train)
    check_temporal(df, X, y)
    check_seeds(X_train, y_train, X_test, y_test)
    if "--quick" not in sys.argv:
        check_model_variants(df, X_train, y_train)
