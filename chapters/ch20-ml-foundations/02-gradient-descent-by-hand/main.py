"""Chapter 20.2: gradient descent, written by hand with NumPy.

Run it:
    uv run chapters/ch20-ml-foundations/02-gradient-descent-by-hand/main.py
"""

import time
from dataclasses import dataclass, field

import numpy as np

TEMPS = np.array([12, 14, 15, 17, 18, 20, 21, 23, 24, 26], dtype=float)
CUPS = np.array([182, 175, 170, 160, 158, 147, 140, 133, 128, 117], dtype=float)


@dataclass
class History:
    losses: list[float] = field(default_factory=list)


def gradients(
    x: np.ndarray, y: np.ndarray, w: float, b: float
) -> tuple[float, float, float]:
    """Loss (MSE) and its slopes with respect to w and b.

    loss = mean((w*x + b - y)**2)
    d loss / d w = mean(2 * error * x)
    d loss / d b = mean(2 * error)
    """
    error = w * x + b - y
    return (
        float(np.mean(error**2)),
        float(np.mean(2 * error * x)),
        float(np.mean(2 * error)),
    )


def train(
    x: np.ndarray,
    y: np.ndarray,
    *,
    lr: float,
    epochs: int,
    w: float = 0.0,
    b: float = 0.0,
) -> tuple[float, float, History]:
    history = History()
    for _ in range(epochs):
        loss, dw, db = gradients(x, y, w, b)
        history.losses.append(loss)
        if not np.isfinite(loss):
            break  # diverged: the steps were too big
        w -= lr * dw  # step downhill: against the slope
        b -= lr * db
    return w, b, history


def standardise(x: np.ndarray) -> tuple[np.ndarray, float, float]:
    mean, std = float(x.mean()), float(x.std())
    return (x - mean) / std, mean, std


def train_minibatch(
    x: np.ndarray,
    y: np.ndarray,
    *,
    lr: float,
    epochs: int,
    batch_size: int,
    seed: int = 0,
) -> tuple[float, float, History]:
    """Stochastic gradient descent: each step uses a small random batch, not all the data."""
    rng = np.random.default_rng(seed)
    w = b = 0.0
    history = History()
    for _ in range(epochs):
        order = rng.permutation(len(x))  # shuffle every epoch
        for start in range(0, len(x), batch_size):
            batch = order[start : start + batch_size]
            _, dw, db = gradients(x[batch], y[batch], w, b)
            w -= lr * dw
            b -= lr * db
        history.losses.append(gradients(x, y, w, b)[0])
    return w, b, history


def learning_rates_demo() -> None:
    for lr in (0.0001, 0.001, 0.005):
        w, b, h = train(TEMPS, CUPS, lr=lr, epochs=200)
        print(
            f"lr={lr:<7} loss after 1, 10, 200 steps: {h.losses[0]:9.1f} {h.losses[9]:9.1f} {h.losses[-1]:12.4g}"
        )


def scaling_demo() -> None:
    xs, mean, std = standardise(TEMPS)
    w_s, b_s, h = train(xs, CUPS, lr=0.1, epochs=100)
    w, b = w_s / std, b_s - w_s * mean / std  # back to cups per °C
    print(
        f"standardised x, lr=0.1: loss {h.losses[-1]:.2f} after 100 steps -> w={w:+.2f}, b={b:.1f}"
    )


def big_data_demo(n: int = 1_000_000) -> None:
    rng = np.random.default_rng(42)
    x = rng.normal(size=n)
    y = 3.0 * x + 5.0 + rng.normal(scale=0.5, size=n)
    start = time.perf_counter()
    w, b, h = train_minibatch(x, y, lr=0.05, epochs=1, batch_size=256)
    elapsed = time.perf_counter() - start
    print(
        f"{n:,} points, one pass of mini-batches of 256: w={w:.3f}, b={b:.3f}, loss {h.losses[-1]:.3f} in {elapsed:.1f} s"
    )


def main() -> None:
    learning_rates_demo()
    scaling_demo()
    big_data_demo()


if __name__ == "__main__":
    main()
