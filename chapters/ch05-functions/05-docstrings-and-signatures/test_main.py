import doctest
import sys

import main as emi_module
import pytest
from main import emi


def test_docstring_examples_pass(monkeypatch):
    # Many topic folders have a main.py; make sure "main" means this one while
    # doctest looks up where each function came from.
    monkeypatch.setitem(sys.modules, "main", emi_module)
    result = doctest.testmod(emi_module)
    assert result.attempted == 2
    assert result.failed == 0


def test_emi_values():
    assert emi(500_000, 9.5, 60) == 10500.93


def test_emi_rejects_bad_input():
    with pytest.raises(ValueError):
        emi(1000, 10, 0)


def test_total_paid_is_more_than_principal():
    assert emi(100_000, 12, 12) * 12 > 100_000
