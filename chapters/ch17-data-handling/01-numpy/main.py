"""Chapter 17.1: NumPy — fast arrays of numbers.

Run it:
    uv run chapters/ch17-data-handling/01-numpy/main.py
"""

import time

import numpy as np


def basics() -> None:
    temps = np.array([31.5, 33.0, 29.8, 35.2, 36.1, 34.4, 30.0])  # a week in Jaipur
    print(temps.dtype, temps.shape, temps.ndim)
    print(
        temps.mean().round(2), temps.max(), temps.argmax()
    )  # argmax: index of the max
    print((temps * 9 / 5 + 32).round(1))  # whole-array arithmetic, no loop
    print(temps[temps > 33])  # boolean mask
    print(np.where(temps > 33, "hot", "ok"))


def two_d() -> None:
    # rows = 3 shops, columns = 4 quarters of sales (lakh rupees)
    sales = np.array([[12, 15, 14, 20], [8, 9, 11, 10], [20, 18, 25, 30]])
    print(sales.shape, sales.sum(), sales.sum(axis=0), sales.sum(axis=1))
    print(sales[2, 3], sales[:, 0], sales[1])
    growth = (
        sales / sales[:, :1] - 1
    )  # broadcasting: each row divided by its first column
    print((growth * 100).round(0))


def speed(n: int = 1_000_000) -> tuple[float, float]:
    values = list(range(n))
    start = time.perf_counter()
    py = sum(v * v for v in values)
    python_time = time.perf_counter() - start

    arr = np.arange(n, dtype=np.int64)
    start = time.perf_counter()
    npy = int((arr * arr).sum())
    numpy_time = time.perf_counter() - start
    assert py == npy
    return python_time, numpy_time


def linear_algebra() -> np.ndarray:
    """A tiny 'model': predicted price = features @ weights (Chapter 20 builds on this)."""
    features = np.array(
        [[1200, 2, 5], [800, 1, 10], [1500, 3, 2]]
    )  # sq ft, bedrooms, age
    weights = np.array([4_000, 250_000, -30_000])
    return features @ weights


def random_numbers(seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(
        seed
    )  # always use a seeded Generator for repeatable results
    return rng.normal(loc=170, scale=8, size=5).round(1)


def main() -> None:
    basics()
    print()
    two_d()
    print()
    python_time, numpy_time = speed()
    print(
        f"sum of squares: Python {python_time * 1000:.0f} ms, NumPy {numpy_time * 1000:.1f} ms"
    )
    print(linear_algebra())
    print(random_numbers())


if __name__ == "__main__":
    main()
