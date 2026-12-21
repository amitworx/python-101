import numpy as np
import pytest

# PyTorch is optional: these tests run only where it's installed
torch = pytest.importorskip("torch")

from main import CUPS, TEMPS, autograd_demo, train_line, train_xor  # noqa: E402


def test_autograd_gradient_by_hand() -> None:
    assert autograd_demo() == -36.0


def test_linear_matches_least_squares() -> None:
    w, b, _ = train_line()
    w_exact, b_exact = np.polyfit(TEMPS, CUPS, 1)
    assert w == pytest.approx(w_exact, rel=1e-3)
    assert b == pytest.approx(b_exact, rel=1e-3)


def test_xor() -> None:
    assert train_xor() == [0, 1, 1, 0]
