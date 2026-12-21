"""Chapter 10.5 mini project: validate messy customer records with Pydantic.

Reads a CSV export, cleans what it can, rejects what it can't (with reasons),
and writes clean records to JSON Lines and rejects to a CSV for someone to fix.

Run it:
    uv run chapters/ch10-data-modelling/05-project-record-validator/validate_customers.py
"""

import csv
import re
import sys
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    ValidationError,
)

HERE = Path(__file__).parent


class Plan(StrEnum):
    FREE = "free"
    PRO = "pro"


def _indian_mobile(value: str) -> str:
    digits = re.sub(r"[\s-]", "", str(value)).removeprefix("+91")
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not re.fullmatch(r"[6-9]\d{9}", digits):
        raise ValueError("must be a 10-digit Indian mobile number")
    return digits


def _flexible_date(value: str) -> date:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError("use YYYY-MM-DD or DD/MM/YYYY")


def _tidy_name(value: str) -> str:
    name = " ".join(str(value).split()).title()
    if len(name) < 2:
        raise ValueError("must have at least 2 characters")
    return name


def _blank_to_zero(value: str) -> str:
    return value if str(value).strip() else "0"


Mobile = Annotated[str, BeforeValidator(_indian_mobile)]
FlexibleDate = Annotated[date, BeforeValidator(_flexible_date)]
Money = Annotated[
    Decimal, BeforeValidator(_blank_to_zero), Field(ge=0, decimal_places=2)
]
Name = Annotated[str, BeforeValidator(_tidy_name)]
PlanName = Annotated[Plan, BeforeValidator(lambda v: str(v).strip().lower())]


class Customer(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, frozen=True)

    id: int
    name: Name
    email: EmailStr
    phone: Mobile
    signup_date: FlexibleDate
    plan: PlanName
    monthly_spend: Money


def validate_rows(
    rows: list[dict[str, str]],
) -> tuple[list[Customer], list[dict[str, str]]]:
    good: list[Customer] = []
    bad: list[dict[str, str]] = []
    for row in rows:
        try:
            good.append(Customer.model_validate(row))
        except ValidationError as error:
            reasons = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in error.errors())
            bad.append({**row, "errors": reasons})
    return good, bad


def write_outputs(
    folder: Path, good: list[Customer], bad: list[dict[str, str]]
) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "clean.jsonl").open("w", encoding="utf-8") as file:
        for customer in good:
            file.write(customer.model_dump_json() + "\n")
    if bad:
        with (folder / "rejected.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(bad[0]))
            writer.writeheader()
            writer.writerows(bad)


def main(argv: list[str]) -> None:
    source = Path(argv[1]) if len(argv) > 1 else HERE / "data" / "customers.csv"
    with source.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    good, bad = validate_rows(rows)
    print(f"{len(rows)} rows: {len(good)} clean, {len(bad)} rejected\n")
    for c in good:
        print(
            f"  ✓ {c.id} {c.name:<12} {c.email:<24} {c.phone} {c.signup_date} {c.plan:<4} {c.monthly_spend:>8}"
        )
    for row in bad:
        print(f"  ✗ {row['id']}: {row['errors']}")
    write_outputs(HERE / "output", good, bad)


if __name__ == "__main__":
    main(sys.argv)
