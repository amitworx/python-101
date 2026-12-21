"""Exercise 17.1: moving averages and outliers with NumPy."""

import numpy as np


def moving_average(values: np.ndarray, window: int) -> np.ndarray:
    if not 1 <= window <= len(values):
        raise ValueError("window must be between 1 and the number of values")
    return np.convolve(values, np.ones(window) / window, mode="valid")


def outliers(values: np.ndarray, threshold: float = 2.0) -> np.ndarray:
    """Indexes of values more than `threshold` standard deviations from the mean."""
    z = (values - values.mean()) / values.std()
    return np.flatnonzero(np.abs(z) > threshold)


if __name__ == "__main__":
    daily_orders = np.array([52, 48, 55, 51, 49, 160, 53, 50, 47, 54, 3, 52])
    print(moving_average(daily_orders, 3).round(1))
    print("outlier days:", outliers(daily_orders))
