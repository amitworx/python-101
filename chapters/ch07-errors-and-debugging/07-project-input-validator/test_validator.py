from datetime import date

import pytest
from validator import (
    ValidationError,
    ask_field,
    clean_birth_date,
    clean_email,
    clean_mobile,
    clean_name,
    validate,
)

TODAY = date(2027, 1, 15)


def test_clean_name():
    assert clean_name("  amit   o'brien-sharma ") == "amit o'brien-sharma"
    for bad in ["A", "R2D2"]:
        with pytest.raises(ValidationError):
            clean_name(bad)


def test_clean_email():
    assert clean_email(" Amit@Example.COM ") == "amit@example.com"
    with pytest.raises(ValidationError):
        clean_email("amit@")


@pytest.mark.parametrize("value", ["9876543210", "+91 98765-43210", "98765 43210"])
def test_clean_mobile_accepts(value):
    assert clean_mobile(value) == "9876543210"


@pytest.mark.parametrize("value", ["12345", "5876543210", "98765432101"])
def test_clean_mobile_rejects(value):
    with pytest.raises(ValidationError):
        clean_mobile(value)


def test_birth_date_rules():
    assert clean_birth_date("2000-01-15", today=TODAY) == date(2000, 1, 15)
    assert clean_birth_date("2009-01-15", today=TODAY) == date(2009, 1, 15)  # 18 today
    with pytest.raises(ValidationError, match="age 17"):
        clean_birth_date("2009-01-16", today=TODAY)
    with pytest.raises(ValidationError, match="format"):
        clean_birth_date("2015-02-30", today=TODAY)
    with pytest.raises(ValidationError, match="future"):
        clean_birth_date("2030-01-01", today=TODAY)


def test_validate_collects_all_problems():
    with pytest.raises(ExceptionGroup) as info:
        validate({"name": "A", "email": "x", "mobile": "1", "birth_date": "nope"})
    assert [e.field for e in info.value.exceptions] == [
        "name",
        "email",
        "mobile",
        "birth_date",
    ]


def test_validate_good_record():
    record = {
        "name": "Asha Rao",
        "email": "asha@x.in",
        "mobile": "9123456789",
        "birth_date": "1995-06-01",
    }
    assert validate(record)["mobile"] == "9123456789"


def test_ask_field_retries():
    answers = iter(["bad", "+91 91234 56789"])
    said = []
    assert (
        ask_field("mobile", ask=lambda _p: next(answers), say=said.append)
        == "9123456789"
    )
    assert said == ["  ✗ must be a 10-digit Indian mobile number. Please try again."]
