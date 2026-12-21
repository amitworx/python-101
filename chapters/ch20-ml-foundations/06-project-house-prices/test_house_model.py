from pathlib import Path

import house_model
import joblib
import pandas as pd
import pytest
from house_model import candidates, compare, load, predict_one, preprocessor
from make_data import DATA, make
from sklearn.model_selection import train_test_split

HOUSE = {
    "locality": "Mansarovar",
    "area_sqft": 1200,
    "bedrooms": 2,
    "bathrooms": 2,
    "age_years": 5.0,
    "distance_km": 10.0,
    "parking": True,
}


def test_data_file_matches_generator() -> None:
    saved = pd.read_csv(DATA)
    pd.testing.assert_frame_equal(saved, make(), check_dtype=False)


def test_data_has_some_missing_ages() -> None:
    X, y = load()
    assert len(X) == 2_000
    assert 0 < X["age_years"].isna().sum() < 100
    assert y.min() > 0


def test_preprocessor_columns() -> None:
    X, _ = load()
    out = preprocessor().fit_transform(X)
    assert out.shape == (2_000, 5 + 6 + 1)  # 5 numeric, 6 localities one-hot, parking
    assert not pd.isna(out).any()  # missing ages were filled in


@pytest.fixture(scope="module")
def trained() -> tuple:  # type: ignore[type-arg]
    X, y = load()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=7
    )
    model = candidates()["gradient boosting"].fit(X_train, y_train)
    return model, X_train, y_train, X_test, y_test


def test_models_beat_baseline() -> None:
    X, y = load()
    table = compare(X.iloc[:600], y.iloc[:600], cv=3)
    assert table.iloc[-1]["model"] == "baseline (mean)"
    assert table.iloc[0]["MAE"] < table.iloc[-1]["MAE"] / 2


def test_sensible_predictions(trained: tuple) -> None:  # type: ignore[type-arg]
    model, *_ = trained
    small = predict_one(model, **HOUSE)
    bigger = predict_one(model, **(HOUSE | {"area_sqft": 2000, "bedrooms": 3}))
    central = predict_one(
        model, **(HOUSE | {"locality": "C-Scheme", "distance_km": 1.5})
    )
    assert small < bigger
    assert small < central


def test_save_and_load(trained: tuple, tmp_path: Path) -> None:  # type: ignore[type-arg]
    model, *_, X_test, _ = trained
    joblib.dump(model, tmp_path / "m.joblib")
    loaded = joblib.load(tmp_path / "m.joblib")
    assert (loaded.predict(X_test) == model.predict(X_test)).all()


def test_predict_cli(
    trained: tuple, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:  # type: ignore[type-arg]
    import predict

    model, *_ = trained
    path = tmp_path / "m.joblib"
    joblib.dump(model, path)
    monkeypatch.setattr(predict, "MODEL", path)
    message = predict.main(
        ["--locality", "Mansarovar", "--area", "1200", "--bedrooms", "2"]
    )
    assert message.startswith("Estimated price: ₹")
    assert house_model.MODEL.name == "house_model.joblib"
