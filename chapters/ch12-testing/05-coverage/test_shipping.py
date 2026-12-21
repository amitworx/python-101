import pytest
from shipping import shipping_cost


def test_basic():
    assert shipping_cost(1, "local") == 40


def test_heavier_parcels_cost_more():
    assert shipping_cost(3, "national") == 160


def test_express_doubles():
    assert shipping_cost(1, "local", express=True) == 80


@pytest.mark.parametrize(("weight", "zone"), [(0, "local"), (1, "moon")])
def test_bad_input(weight, zone):
    with pytest.raises(ValueError):
        shipping_cost(weight, zone)


def test_no_express_international():
    with pytest.raises(ValueError, match="express"):
        shipping_cost(2, "international", express=True)
