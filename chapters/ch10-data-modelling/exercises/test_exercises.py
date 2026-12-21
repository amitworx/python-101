import pytest
from ex1_inventory import Item, by_value
from ex2_traffic_light import Light, cycle_length
from ex3_weather import summarise
from ex4_signup import Signup
from ex5_duplicates import validate_unique
from pydantic import ValidationError


def test_inventory():
    items = [Item("a", "A", 10, 1), Item("b", "B", 5, 10)]
    assert [i.sku for i in by_value(items)] == ["b", "a"]
    with pytest.raises(ValueError):
        Item("c", "C", -1)
    with pytest.raises(AttributeError):
        items[0].colour = "red"  # slots: no new attributes


def test_traffic_light():
    assert Light.AMBER.next() is Light.RED
    assert Light("green").next() is Light.AMBER
    assert cycle_length() == 60


def test_weather():
    data = {
        "city": "X",
        "current": {"temp_c": 20.6, "humidity": 50, "condition": "Rain"},
    }
    assert summarise(data) == "X: 21°C, rain, humidity 50%"
    data["alerts"] = ["flood"]
    assert summarise(data).endswith("1 alert(s): flood")


def test_signup():
    ok = Signup(
        username="asha_r",
        email="a@b.co",
        password="0123456789",
        confirm_password="0123456789",
    )
    assert "0123456789" not in repr(ok)
    with pytest.raises(ValidationError, match="passwords do not match"):
        Signup(
            username="asha_r",
            email="a@b.co",
            password="0123456789",
            confirm_password="x123456789",
        )
    with pytest.raises(ValidationError):
        Signup(
            username="1bad",
            email="a@b.co",
            password="0123456789",
            confirm_password="0123456789",
        )


def test_duplicates():
    base = {
        "phone": "9829012345",
        "signup_date": "2026-01-01",
        "plan": "pro",
        "monthly_spend": "1",
    }
    rows = [
        {"id": "1", "name": "Asha", "email": "a@example.com", **base},
        {"id": "2", "name": "Asha", "email": "A@example.com", **base},
        {"id": "3", "name": "Ravi", "email": "r@example.com", **base},
    ]
    good, bad = validate_unique(rows)
    assert [c.id for c in good] == [3]
    assert [b["id"] for b in bad] == ["1", "2"]
