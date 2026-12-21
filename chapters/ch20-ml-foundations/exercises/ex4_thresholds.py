"""Exercise 20.4: precision and recall by hand, and how the threshold trades one for the other."""

import numpy as np


def confusion(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[int, int, int, int]:
    """(true positives, false positives, false negatives, true negatives)."""
    tp = int(np.sum((y_pred == 1) & (y_true == 1)))
    fp = int(np.sum((y_pred == 1) & (y_true == 0)))
    fn = int(np.sum((y_pred == 0) & (y_true == 1)))
    tn = int(np.sum((y_pred == 0) & (y_true == 0)))
    return tp, fp, fn, tn


def precision_recall(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, float]:
    tp, fp, fn, _ = confusion(y_true, y_pred)
    # of those flagged, how many were right?
    precision = tp / (tp + fp) if tp + fp else 0.0
    # of the real ones, how many were found?
    recall = tp / (tp + fn) if tp + fn else 0.0
    return precision, recall


def at_threshold(probabilities: np.ndarray, threshold: float) -> np.ndarray:
    return (probabilities >= threshold).astype(int)
