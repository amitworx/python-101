from main import classification, cross_validation, regression


def test_regression_beats_baseline() -> None:
    r = regression()
    assert r["linear MAE"] < r["baseline MAE"]
    assert 0.3 < r["linear R²"] < 0.7


def test_classification() -> None:
    baseline, accuracy, matrix, report = classification()
    assert baseline < 0.7 < 0.95 < accuracy
    assert matrix.sum() == 143  # 25% of 569, rounded up
    assert matrix.trace() / matrix.sum() == accuracy
    assert "malignant" in report


def test_cross_validation() -> None:
    scores = cross_validation()
    assert len(scores) == 5
    assert scores.mean() > 0.95
