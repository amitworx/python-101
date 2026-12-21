"""Exercise 20.3: let cross-validation choose the polynomial degree and ridge strength."""

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler


def make_data(n: int = 120, seed: int = 5) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, 6, size=n)
    return x.reshape(-1, 1), np.sin(x) + rng.normal(scale=0.25, size=n)


def search(X: np.ndarray, y: np.ndarray) -> GridSearchCV:
    pipeline = Pipeline(
        [
            ("poly", PolynomialFeatures(include_bias=False)),
            ("scale", StandardScaler()),
            ("ridge", Ridge()),
        ]
    )
    grid = {"poly__degree": [1, 2, 3, 5, 9], "ridge__alpha": [0.001, 0.1, 10.0]}
    return GridSearchCV(pipeline, grid, cv=5, scoring="neg_mean_squared_error").fit(
        X, y
    )


if __name__ == "__main__":
    result = search(*make_data())
    print(result.best_params_, f"CV MSE {-result.best_score_:.3f}")
