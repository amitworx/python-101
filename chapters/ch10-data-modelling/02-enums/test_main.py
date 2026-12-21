import json

import pytest
from main import OrderStatus, Planet, Priority, advance, label


def test_str_enum_behaves_like_text():
    assert OrderStatus.PAID == "paid"
    assert json.dumps({"s": OrderStatus.PAID}) == '{"s": "paid"}'
    assert OrderStatus("paid") is OrderStatus.PAID


def test_invalid_value():
    with pytest.raises(ValueError):
        OrderStatus("lost")


def test_transitions():
    assert advance(OrderStatus.PAID, OrderStatus.SHIPPED) is OrderStatus.SHIPPED
    with pytest.raises(ValueError, match="can't go from delivered to pending"):
        advance(OrderStatus.DELIVERED, OrderStatus.PENDING)


def test_label_and_int_enum():
    assert label(OrderStatus.CANCELLED).endswith("cancelled")
    assert max(Priority) is Priority.HIGH


def test_enum_with_data():
    assert 9.7 < Planet.EARTH.surface_gravity < 9.9
