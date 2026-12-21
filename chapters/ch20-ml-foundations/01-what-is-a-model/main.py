"""Chapter 20.1: what a model is: a function with parameters, learnt from data.

Run it:
    uv run chapters/ch20-ml-foundations/01-what-is-a-model/main.py
"""

import numpy as np

# A tea stall's daily sales (cups) and the day's maximum temperature (°C) in Jaipur, one winter.
TEMPS = np.array([12, 14, 15, 17, 18, 20, 21, 23, 24, 26], dtype=float)
CUPS = np.array([182, 175, 170, 160, 158, 147, 140, 133, 128, 117], dtype=float)


def rule_based(temp: float) -> float:
    """A human-written rule: 'about 150 cups, more when it's cold'."""
    return 200 if temp < 16 else 150 if temp < 22 else 120


def linear_model(temp: float | np.ndarray, w: float, b: float) -> float | np.ndarray:
    """A model is a function with adjustable numbers (parameters): here a straight line."""
    return w * temp + b


def mse(predictions: np.ndarray, targets: np.ndarray) -> float:
    """Mean squared error: the average of the squared mistakes. Lower is better."""
    return float(np.mean((predictions - targets) ** 2))


def fit_line(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Least squares: the w and b with the smallest possible MSE, solved exactly."""
    w, b = np.polyfit(x, y, deg=1)
    return float(w), float(b)


def main() -> None:
    rule_predictions = np.array([rule_based(t) for t in TEMPS])
    print(f"rule-based MSE: {mse(rule_predictions, CUPS):.1f}")

    for w, b in [(-3.0, 210.0), (-5.0, 240.0), (-4.5, 235.0)]:
        print(
            f"guess w={w:+.1f}, b={b:.0f}: MSE {mse(linear_model(TEMPS, w, b), CUPS):7.1f}"
        )

    w, b = fit_line(TEMPS, CUPS)
    print(
        f"learnt  w={w:+.2f}, b={b:.1f}: MSE {mse(linear_model(TEMPS, w, b), CUPS):7.1f}"
    )
    print(
        f"each extra degree costs about {-w:.1f} cups; at 19°C expect {linear_model(19, w, b):.0f} cups"
    )
    print(
        f"at 45°C the line says {linear_model(45, w, b):.0f} cups: models only know what their data showed them"
    )


if __name__ == "__main__":
    main()
