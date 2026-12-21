import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer, load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    mean_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    root_mean_squared_error,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch20_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_ex1_metrics() -> None:
    ex1 = load("ex1_metrics")
    y, pred = np.array([3.0, 5.0, 7.0, 9.0]), np.array([2.0, 5.0, 8.0, 11.0])
    assert ex1.mae(y, pred) == 1.0  # (1 + 0 + 1 + 2) / 4
    assert ex1.rmse(y, pred) == pytest.approx(np.sqrt(6 / 4))
    assert ex1.r2(y, pred) == pytest.approx(1 - 6 / 20)  # mean 6: squares 9 + 1 + 1 + 9
    assert ex1.mae(y, pred) == mean_absolute_error(y, pred)
    assert ex1.rmse(y, pred) == pytest.approx(root_mean_squared_error(y, pred))
    assert ex1.r2(y, pred) == pytest.approx(r2_score(y, pred))


def test_ex2_knn_matches_sklearn() -> None:
    ex2 = load("ex2_knn")
    X, y = load_iris(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=0, stratify=y
    )
    ours = ex2.KNN(k=5).fit(X_train, y_train).predict(X_test)
    theirs = KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train).predict(X_test)
    assert (ours == y_test).mean() > 0.9
    assert (ours == theirs).mean() > 0.95


def test_ex3_grid_search() -> None:
    ex3 = load("ex3_grid_search")
    result = ex3.search(*ex3.make_data())
    # a straight line can't follow a sine wave
    assert result.best_params_["poly__degree"] >= 3
    assert -result.best_score_ < 0.1


def test_ex4_precision_recall() -> None:
    ex4 = load("ex4_thresholds")
    y_true = np.array([1, 1, 1, 0, 0, 0, 0, 1])
    y_pred = np.array([1, 0, 1, 1, 0, 0, 0, 1])
    assert ex4.confusion(y_true, y_pred) == (3, 1, 1, 3)
    assert ex4.precision_recall(y_true, y_pred) == (0.75, 0.75)
    assert ex4.precision_recall(y_true, y_pred)[0] == precision_score(y_true, y_pred)
    assert ex4.precision_recall(y_true, y_pred)[1] == recall_score(y_true, y_pred)

    X, y = load_breast_cancer(return_X_y=True)
    malignant = 1 - y  # treat "malignant" as the positive class
    model = LogisticRegression(max_iter=5_000).fit(
        StandardScaler().fit_transform(X), malignant
    )
    p = model.predict_proba(StandardScaler().fit_transform(X))[:, 1]
    recall_low = ex4.precision_recall(malignant, ex4.at_threshold(p, 0.1))[1]
    recall_high = ex4.precision_recall(malignant, ex4.at_threshold(p, 0.9))[1]
    assert recall_low >= recall_high  # a lower threshold finds more of the real cases


def test_ex5_logistic_gd() -> None:
    ex5 = load("ex5_logistic_gd")
    X, y = load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    scaler = StandardScaler().fit(X_train)
    w, b, losses = ex5.train(scaler.transform(X_train), y_train)
    assert losses[-1] < losses[0]
    assert (ex5.predict(scaler.transform(X_test), w, b) == y_test).mean() > 0.95
