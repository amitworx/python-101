"""Chapter 20.3: the scikit-learn workflow: split, fit, predict, evaluate.

Run it:
    uv run chapters/ch20-ml-foundations/03-scikit-learn/main.py
"""

import numpy as np
from sklearn.datasets import load_breast_cancer, load_diabetes
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    mean_absolute_error,
    r2_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42


def regression() -> dict[str, float]:
    """Predict disease progression a year later from 10 measurements (442 patients)."""
    X, y = load_diabetes(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=SEED
    )

    # always predicts the average
    baseline = DummyRegressor(strategy="mean").fit(X_train, y_train)
    model = LinearRegression().fit(X_train, y_train)

    results = {
        "baseline MAE": mean_absolute_error(y_test, baseline.predict(X_test)),
        "linear MAE": mean_absolute_error(y_test, model.predict(X_test)),
        "linear R²": r2_score(y_test, model.predict(X_test)),
    }
    return {k: round(float(v), 3) for k, v in results.items()}


def classification() -> tuple[float, float, np.ndarray, str]:
    """Is a breast tumour malignant or benign? 569 samples, 30 measurements each."""
    data = load_breast_cancer()
    X_train, X_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=0.25, random_state=SEED, stratify=data.target
    )
    baseline = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    # A pipeline: scale the features, then classify. Fitted as one unit, so the
    # scaler only ever learns from training data.
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1_000))
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    report = classification_report(
        y_test, predictions, target_names=list(data.target_names), digits=3
    )
    return (
        float(accuracy_score(y_test, baseline.predict(X_test))),
        float(accuracy_score(y_test, predictions)),
        confusion_matrix(y_test, predictions),
        str(report),
    )


def cross_validation() -> np.ndarray:
    """Five different train/test splits give five scores: a fairer picture than one split."""
    data = load_breast_cancer()
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1_000))
    return cross_val_score(model, data.data, data.target, cv=5, scoring="accuracy")


def main() -> None:
    print("regression:", regression())
    baseline_acc, acc, matrix, report = classification()
    print(
        f"classification accuracy: baseline {baseline_acc:.3f}, logistic regression {acc:.3f}"
    )
    print("confusion matrix (rows = truth, columns = prediction; malignant, benign):")
    print(matrix)
    print(report)
    scores = cross_validation()
    print(
        f"5-fold cross-validation: {np.round(scores, 3)} mean {scores.mean():.3f} ± {scores.std():.3f}"
    )


if __name__ == "__main__":
    main()
