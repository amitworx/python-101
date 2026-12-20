import pytest
from main import (
    add_item,
    add_item_buggy,
    average,
    distance,
    html_tag,
    make_label,
    price_with_tax,
)


def test_defaults_and_keywords():
    assert price_with_tax(1000) == 1180.0
    assert price_with_tax(rate=12, price=500) == 560.0


def test_keyword_only():
    assert make_label("tea", uppercase=True) == "TEA"
    with pytest.raises(TypeError):
        make_label("tea", True)


def test_positional_only():
    assert distance(3, 4) == 5.0
    with pytest.raises(TypeError):
        distance(x=3, y=4)


def test_star_args():
    assert average(1, 2, 3) == 2
    assert average(*[10, 20]) == 15
    with pytest.raises(ValueError):
        average()


def test_kwargs():
    assert html_tag("p", "Hi", id="x") == '<p id="x">Hi</p>'


def test_mutable_default_bug():
    first = add_item_buggy("a")
    second = add_item_buggy("b")
    assert second == ["a", "b"] and first is second
    assert add_item("a") == ["a"]
    assert add_item("b") == ["b"]
