import math

import pytest
from main import bmi, bmi_category, describe_bmi, print_banner


def test_bmi():
    assert math.isclose(bmi(68, 1.75), 22.204, rel_tol=1e-3)


@pytest.mark.parametrize(
    ("value", "label"),
    [(18.4, "underweight"), (18.5, "healthy"), (25, "overweight"), (30, "obese")],
)
def test_category_boundaries(value, label):
    assert bmi_category(value) == label


def test_describe():
    assert describe_bmi(68, 1.75) == "BMI 22.2 (healthy)"


def test_banner_returns_none(capsys):
    assert print_banner("Hi") is None
    assert capsys.readouterr().out == "======\n| Hi |\n======\n"
