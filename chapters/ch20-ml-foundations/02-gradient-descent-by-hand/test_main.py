import numpy as np
import pytest
from main import CUPS, TEMPS, gradients, standardise, train, train_minibatch


def test_gradients_by_hand() -> None:
    # x = [1, 2], y = [3, 5], w = 1, b = 0 -> errors [-2, -3]
    loss, dw, db = gradients(np.array([1.0, 2.0]), np.array([3.0, 5.0]), 1.0, 0.0)
    assert loss == pytest.approx((4 + 9) / 2)
    assert dw == pytest.approx((2 * -2 * 1 + 2 * -3 * 2) / 2)  # -8
    assert db == pytest.approx((2 * -2 + 2 * -3) / 2)  # -5


def test_gradient_matches_numerical_slope() -> None:
    """Check the calculus: nudge w a tiny bit and see how the loss changes."""
    x, y, w, b, h = TEMPS, CUPS, -2.0, 100.0, 1e-6
    _, dw, db = gradients(x, y, w, b)
    assert dw == pytest.approx(
        (gradients(x, y, w + h, b)[0] - gradients(x, y, w - h, b)[0]) / (2 * h),
        rel=1e-4,
    )
    assert db == pytest.approx(
        (gradients(x, y, w, b + h)[0] - gradients(x, y, w, b - h)[0]) / (2 * h),
        rel=1e-4,
    )


def test_loss_goes_down_with_a_sensible_rate() -> None:
    _, _, h = train(TEMPS, CUPS, lr=0.001, epochs=50)
    assert h.losses[-1] < h.losses[0]


def test_too_big_a_rate_diverges() -> None:
    _, _, h = train(TEMPS, CUPS, lr=0.005, epochs=200)
    assert h.losses[-1] > h.losses[0] * 1e6


def test_standardised_training_finds_least_squares_answer() -> None:
    xs, mean, std = standardise(TEMPS)
    w_s, b_s, _ = train(xs, CUPS, lr=0.1, epochs=300)
    w_exact, b_exact = np.polyfit(TEMPS, CUPS, 1)
    assert w_s / std == pytest.approx(w_exact, rel=1e-3)
    assert b_s - w_s * mean / std == pytest.approx(b_exact, rel=1e-3)


def test_minibatch_recovers_true_parameters() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=20_000)
    y = 3.0 * x + 5.0 + rng.normal(scale=0.5, size=20_000)
    w, b, _ = train_minibatch(x, y, lr=0.05, epochs=2, batch_size=64)
    assert (w, b) == (pytest.approx(3.0, abs=0.05), pytest.approx(5.0, abs=0.05))
