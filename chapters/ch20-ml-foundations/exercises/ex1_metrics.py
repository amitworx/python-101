"""Exercise 20.1: regression metrics by hand."""

import numpy as np


def mae(y: np.ndarray, pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y - pred)))


def rmse(y: np.ndarray, pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y - pred) ** 2)))


def r2(y: np.ndarray, pred: np.ndarray) -> float:
    """1 - (model's squared error) / (squared error of always predicting the mean)."""
    return float(1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2))
