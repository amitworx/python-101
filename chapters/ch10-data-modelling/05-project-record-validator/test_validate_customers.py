import csv
import json
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError
from validate_customers import HERE, Customer, Plan, validate_rows, write_outputs


def load_sample():
    with (HERE / "data" / "customers.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_sample_split():
    good, bad = validate_rows(load_sample())
    assert [c.id for c in good] == [1, 2, 4, 6]
    assert [r["id"] for r in bad] == ["3", "5"]


def test_cleaning():
    good, _ = validate_rows(load_sample())
    asha, ravi, kabir, arjun = good
    assert (
        asha.name == "Asha Rao"
        and asha.email == "ASHA@example.com"
        and asha.phone == "9829012345"
    )
    assert ravi.signup_date == date(2026, 4, 1) and ravi.plan is Plan.FREE
    assert kabir.monthly_spend == Decimal("0") and kabir.phone == "9876543210"
    assert arjun.phone == "8123456789" and arjun.monthly_spend == Decimal("2999.5")


def test_reasons_list_every_problem():
    _, bad = validate_rows(load_sample())
    reasons = bad[0]["errors"]
    for field in ["name", "email", "phone", "signup_date", "plan", "monthly_spend"]:
        assert field + ":" in reasons
    assert "greater than or equal to 0" in bad[1]["errors"]


def test_frozen():
    good, _ = validate_rows(load_sample())
    with pytest.raises(ValidationError):
        good[0].name = "x"


def test_outputs(tmp_path):
    good, bad = validate_rows(load_sample())
    write_outputs(tmp_path, good, bad)
    lines = (tmp_path / "clean.jsonl").read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[0])["signup_date"] == "2026-03-01"
    assert Customer.model_validate_json(lines[1]) == good[1]
    assert (
        "errors"
        in (tmp_path / "rejected.csv").read_text(encoding="utf-8").splitlines()[0]
    )
