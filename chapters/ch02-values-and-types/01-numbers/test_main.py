import math
from decimal import Decimal

import pytest
from main import average, money, split_minutes


def test_average():
    assert math.isclose(average([1, 2, 3, 4]), 2.5)


def test_average_of_empty_list_fails_loudly():
    with pytest.raises(ZeroDivisionError):
        average([])


@pytest.mark.parametrize(
    ("minutes", "expected"), [(135, (2, 15)), (59, (0, 59)), (60, (1, 0))]
)
def test_split_minutes(minutes, expected):
    assert split_minutes(minutes) == expected


def test_float_surprise_is_real():
    assert 0.1 + 0.2 != 0.3
    assert math.isclose(0.1 + 0.2, 0.3)


def test_money_rounds_half_up_exactly():
    assert money("2.675") == Decimal("2.68")
    assert money("10") == Decimal("10.00")
