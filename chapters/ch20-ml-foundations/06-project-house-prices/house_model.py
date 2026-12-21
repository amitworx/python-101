"""Chapter 20.6 project: predict house prices in Jaipur with scikit-learn.

Run it (after make_data.py):
    uv run chapters/ch20-ml-foundations/06-project-house-prices/house_model.py
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).parent
DATA = HERE / "data" / "houses.csv"
MODEL = HERE / "output" / "house_model.joblib"
TARGET = "price_lakh"
NUMERIC = ["area_sqft", "bedrooms", "bathrooms", "age_years", "distance_km"]
CATEGORICAL = ["locality"]
BOOLEAN = ["parking"]
SEED = 7


def load(path: Path = DATA) -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(path)
    return df.drop(columns=TARGET), df[TARGET]


def preprocessor() -> ColumnTransformer:
    """Turn the raw columns into numbers a model can use, learning only from training data."""
    return ColumnTransformer(
        [
            (
                "num",
                make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
                NUMERIC,
            ),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
            ("bool", "passthrough", BOOLEAN),
        ]
    )


def candidates() -> dict[str, Pipeline]:
    return {
        "baseline (mean)": make_pipeline(preprocessor(), DummyRegressor()),
        "linear regression": make_pipeline(preprocessor(), LinearRegression()),
        "random forest": make_pipeline(
            preprocessor(),
            RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=-1),
        ),
        "gradient boosting": make_pipeline(
            preprocessor(), HistGradientBoostingRegressor(random_state=SEED)
        ),
    }


def compare(X: pd.DataFrame, y: pd.Series, cv: int = 5) -> pd.DataFrame:
    """Cross-validated mean absolute error (in lakh) for every candidate, on training data only."""
    rows = []
    for name, model in candidates().items():
        scores = -cross_val_score(model, X, y, cv=cv, scoring="neg_mean_absolute_error")
        rows.append(
            {
                "model": name,
                "MAE": scores.mean().round(2),
                "± (std)": scores.std().round(2),
            }
        )
    return pd.DataFrame(rows).sort_values("MAE").reset_index(drop=True)


def importance(model: Pipeline, X: pd.DataFrame, y: pd.Series) -> pd.Series:
    """How much worse does the model get when one column is shuffled? Bigger = more important."""
    result = permutation_importance(
        model, X, y, scoring="neg_mean_absolute_error", n_repeats=5, random_state=SEED
    )
    return (
        pd.Series(result.importances_mean, index=X.columns)
        .sort_values(ascending=False)
        .round(2)
    )


def predict_one(model: Pipeline, **house: object) -> float:
    return float(model.predict(pd.DataFrame([house]))[0])


def main() -> None:
    X, y = load()
    # The test set is locked away until the very end: one honest final exam.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED
    )
    print(f"training on {len(X_train)} houses, testing on {len(X_test)}\n")

    table = compare(X_train, y_train)
    print(table.to_string(index=False), "\n")

    best_name = table.loc[0, "model"]
    best = candidates()[best_name].fit(X_train, y_train)
    predictions = best.predict(X_test)
    print(f"best: {best_name}")
    print(
        f"test MAE: {mean_absolute_error(y_test, predictions):.2f} lakh, "
        f"MAPE: {100 * mean_absolute_percentage_error(y_test, predictions):.1f}%\n"
    )

    print("permutation importance (lakh of MAE lost when shuffled):")
    print(importance(best, X_test, y_test).to_string(), "\n")

    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(best, MODEL)
    print(f"saved model to {MODEL.relative_to(HERE)}")
    house = {
        "locality": "Malviya Nagar",
        "area_sqft": 1450,
        "bedrooms": 3,
        "bathrooms": 2,
        "age_years": 5,
        "distance_km": 6.2,
        "parking": True,
    }
    print(
        f"a 3-bedroom, 1,450 sq ft flat in Malviya Nagar: about ₹{predict_one(joblib.load(MODEL), **house):.0f} lakh"
    )


if __name__ == "__main__":
    main()
