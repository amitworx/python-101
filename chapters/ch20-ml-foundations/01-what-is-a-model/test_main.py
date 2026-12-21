import numpy as np
import pytest
from main import CUPS, TEMPS, fit_line, linear_model, mse, rule_based


def test_mse_by_hand() -> None:
    # mistakes 1, -2, 3 -> squares 1, 4, 9 -> mean 14/3
    assert mse(np.array([2.0, 3.0, 6.0]), np.array([1.0, 5.0, 3.0])) == pytest.approx(
        14 / 3
    )


def test_rule() -> None:
    assert [rule_based(t) for t in (10, 18, 30)] == [200, 150, 120]


def test_fit_recovers_a_known_line() -> None:
    x = np.arange(10.0)
    w, b = fit_line(x, 3 * x + 7)
    assert (w, b) == (pytest.approx(3), pytest.approx(7))


def test_learnt_line_beats_guesses_and_rule() -> None:
    w, b = fit_line(TEMPS, CUPS)
    learnt = mse(linear_model(TEMPS, w, b), CUPS)
    assert learnt < mse(linear_model(TEMPS, -4.5, 235.0), CUPS)
    assert learnt < mse(np.array([rule_based(t) for t in TEMPS]), CUPS)
    assert w < 0  # hotter days, fewer cups
