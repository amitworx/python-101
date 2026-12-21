import pytest
from main import delivery_fee


def test_free_delivery_for_big_nearby_orders():
    assert delivery_fee(650, 4) == 0


def test_far_orders_pay_even_when_big():
    assert delivery_fee(650, 12) == 75


def test_short_distance_pays_base_fee():
    assert delivery_fee(200, 2) == 30


def test_boundaries():
    assert delivery_fee(500, 10) == 0  # exactly 500 and exactly 10 km are free
    assert delivery_fee(499.99, 10) == 65


def test_negative_input_is_rejected():
    with pytest.raises(ValueError, match="negative"):
        delivery_fee(-1, 5)
