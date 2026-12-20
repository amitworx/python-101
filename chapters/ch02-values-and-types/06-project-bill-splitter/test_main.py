from decimal import Decimal as D

import pytest
from main import parse_amount, split, summary, total_with_tip


def test_parse_amount_handles_commas_and_spaces():
    assert parse_amount(" 1,250.50 ") == D("1250.50")


@pytest.mark.parametrize("bad", ["abc", "", "-5"])
def test_parse_amount_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        parse_amount(bad)


def test_total_with_tip():
    assert total_with_tip(D("1000"), D("10")) == D("1100.00")
    assert total_with_tip(D("999.99"), D("12.5")) == D("1124.99")


def test_split_adds_up_exactly():
    shares = split(D("100.00"), 3)
    assert shares == [D("33.34"), D("33.33"), D("33.33")]
    assert sum(shares) == D("100.00")


def test_split_needs_people():
    with pytest.raises(ValueError):
        split(D("10"), 0)


def test_summary_layout():
    text = summary(D("1000"), D("10"), 3)
    assert text.splitlines() == [
        "Bill        :   1,000.00",
        "Tip (10%)   :     100.00",
        "Total       :   1,100.00",
        "Person 1    :     366.67",
        "Person 2    :     366.67",
        "Person 3    :     366.66",
    ]
