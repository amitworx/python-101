"""Exercise 20.5: logistic regression trained by gradient descent, by hand."""

import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def train(
    X: np.ndarray, y: np.ndarray, lr: float = 0.1, epochs: int = 500
) -> tuple[np.ndarray, float, list[float]]:
    w = np.zeros(X.shape[1])
    b = 0.0
    losses = []
    for _ in range(epochs):
        p = sigmoid(X @ w + b)
        eps = 1e-12
        # log loss
        losses.append(
            float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))
        )
        error = p - y  # the gradient of log loss has this neat form
        w -= lr * (X.T @ error) / len(y)
        b -= lr * float(error.mean())
    return w, b, losses


def predict(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    return (sigmoid(X @ w + b) >= 0.5).astype(int)
