import sys

import pytest
from main import count_items, group_by_first_letter, merge_settings


def test_count_items():
    assert count_items(["a", "b", "a"]) == {"a": 2, "b": 1}


def test_group_by_first_letter():
    assert group_by_first_letter(["Apple", "avocado", "Bean"]) == {
        "a": ["Apple", "avocado"],
        "b": ["Bean"],
    }


def test_merge_right_wins():
    assert merge_settings({"a": 1, "b": 2}, {"b": 3}) == {"a": 1, "b": 3}


def test_missing_key_raises():
    with pytest.raises(KeyError):
        {}["missing"]


def test_dicts_keep_insertion_order():
    d = {"z": 1, "a": 2}
    assert list(d) == ["z", "a"]


@pytest.mark.skipif(sys.version_info < (3, 15), reason="frozendict is new in 3.15")
def test_frozendict():
    from frozen_315 import DEFAULT_PRICES, with_discount

    with pytest.raises(TypeError):
        DEFAULT_PRICES["tea"] = 1
    assert with_discount(DEFAULT_PRICES, 10) == {"tea": 18, "coffee": 36}
    assert hash(DEFAULT_PRICES) == hash(frozendict(coffee=40, tea=20))  # noqa: F821
