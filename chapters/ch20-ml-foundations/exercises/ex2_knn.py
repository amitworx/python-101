"""Exercise 20.2: k-nearest neighbours from scratch."""

from collections import Counter

import numpy as np


class KNN:
    def __init__(self, k: int = 5) -> None:
        self.k = k

    def fit(self, X: np.ndarray, y: np.ndarray) -> KNN:
        self.X, self.y = X, y  # "training" is just remembering the data
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        # distances from every new point to every training point, in one broadcast
        distances = np.sqrt(((X[:, None, :] - self.X[None, :, :]) ** 2).sum(axis=2))
        nearest = np.argsort(distances, axis=1)[:, : self.k]
        return np.array([Counter(self.y[row]).most_common(1)[0][0] for row in nearest])
