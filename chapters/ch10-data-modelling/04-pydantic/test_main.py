from datetime import date
from decimal import Decimal

import pytest
from main import RAW_JSON, Customer, Plan
from pydantic import ValidationError


def test_parses_and_converts_types():
    c = Customer.model_validate_json(RAW_JSON)
    assert c.name == "Asha Rao"
    assert c.email == "Asha@example.com"
    assert c.age == 29 and isinstance(c.age, int)
    assert c.joined == date(2026, 3, 1)
    assert c.credit == Decimal("150.50")
    assert c.plan is Plan.PRO
    assert c.address.pin_code == "302001"


def test_collects_every_error():
    with pytest.raises(ValidationError) as info:
        Customer(name="A", email="nope", age=7, joined="yesterday")
    fields = {e["loc"][0] for e in info.value.errors()}
    assert fields == {"name", "email", "age", "joined"}


def test_nested_error_location():
    with pytest.raises(ValidationError) as info:
        Customer(
            name="Asha",
            email="a@b.co",
            age=30,
            joined="2026-01-01",
            address={"city": "X", "pin_code": "012345"},
        )
    assert info.value.errors()[0]["loc"] == ("address", "pin_code")


def test_round_trip_json():
    c = Customer.model_validate_json(RAW_JSON)
    assert Customer.model_validate_json(c.model_dump_json()) == c


def test_defaults_are_not_shared():
    a = Customer(name="Asha", email="a@b.co", age=30, joined="2026-01-01")
    b = Customer(name="Ravi", email="r@b.co", age=30, joined="2026-01-01")
    a.tags.append("x")
    assert b.tags == []


def test_json_schema():
    schema = Customer.model_json_schema()
    assert schema["properties"]["age"]["minimum"] == 13
    assert "name" in schema["required"]
