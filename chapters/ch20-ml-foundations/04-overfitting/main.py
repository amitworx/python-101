"""Chapter 20.4: overfitting, underfitting, and how to tell.

Run it:
    uv run chapters/ch20-ml-foundations/04-overfitting/main.py
"""

from pathlib import Path

import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeRegressor


def make_data(n: int = 30, seed: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """A smooth curve plus noise: the 'truth' is sin, which no model is told."""
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(0, 6, size=n))
    y = np.sin(x) + rng.normal(scale=0.25, size=n)
    return x.reshape(-1, 1), y


def poly_model(degree: int, alpha: float = 0.0):  # type: ignore[no-untyped-def]
    regressor = Ridge(alpha=alpha) if alpha else LinearRegression()
    return make_pipeline(
        PolynomialFeatures(degree, include_bias=False), StandardScaler(), regressor
    )


def errors_by_degree(degrees: list[int]) -> list[tuple[int, float, float]]:
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.5, random_state=1
    )
    rows = []
    for d in degrees:
        model = poly_model(d).fit(X_train, y_train)
        rows.append(
            (
                d,
                float(mean_squared_error(y_train, model.predict(X_train))),
                float(mean_squared_error(y_test, model.predict(X_test))),
            )
        )
    return rows


def ridge_rescue(degree: int = 9) -> list[tuple[float, float, float]]:
    """Regularisation: penalise big weights, and a too-flexible model calms down."""
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.5, random_state=1
    )
    rows = []
    for alpha in (0.0, 0.001, 0.1, 10.0):
        model = poly_model(degree, alpha).fit(X_train, y_train)
        rows.append(
            (
                alpha,
                float(mean_squared_error(y_train, model.predict(X_train))),
                float(mean_squared_error(y_test, model.predict(X_test))),
            )
        )
    return rows


def tree_depths() -> list[tuple[int | None, float, float]]:
    X, y = make_data(400, seed=3)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.5, random_state=1
    )
    rows = []
    for depth in (1, 3, 5, None):
        tree = DecisionTreeRegressor(max_depth=depth, random_state=0).fit(
            X_train, y_train
        )
        rows.append(
            (
                depth,
                float(mean_squared_error(y_train, tree.predict(X_train))),
                float(mean_squared_error(y_test, tree.predict(X_test))),
            )
        )
    return rows


def plot_fits(path: Path) -> None:
    """Draw the training points and three fitted curves."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    X, y = make_data()
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.5, random_state=1)
    grid = np.linspace(0, 6, 300).reshape(-1, 1)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(X_train, y_train, color="black", zorder=3, label="training data")
    ax.plot(grid, np.sin(grid), color="grey", linestyle=":", label="truth (sin x)")
    for degree, colour in [(1, "#f59e0b"), (3, "#2563eb"), (9, "#dc2626")]:
        ax.plot(
            grid,
            poly_model(degree).fit(X_train, y_train).predict(grid),
            color=colour,
            label=f"degree {degree}",
        )
    ax.set_ylim(-2, 2)
    ax.set_title("Underfitting (1), a good fit (3), overfitting (9)")
    ax.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    print("polynomial degree   train MSE   test MSE")
    for d, train, test in errors_by_degree([1, 3, 6, 9]):
        print(f"{d:>17} {train:>11.3f} {test:>10.3f}")
    print("\ndegree 9 with ridge   train MSE   test MSE")
    for alpha, train, test in ridge_rescue():
        print(f"{'alpha=' + str(alpha):>22} {train:>11.3f} {test:>10.3f}")
    print("\ntree max_depth   train MSE   test MSE")
    for depth, train, test in tree_depths():
        print(f"{str(depth):>14} {train:>11.3f} {test:>10.3f}")
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    plot_fits(out / "fits.png")


if __name__ == "__main__":
    main()
