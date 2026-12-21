"""Exercise 13.5: before.py, fully typed — and the bug the types revealed, fixed."""

import json
from pathlib import Path
from typing import TypedDict


class Row(TypedDict):
    sku: str
    quantity: int


def load(path: Path) -> list[Row]:
    rows: list[Row] = json.loads(path.read_text(encoding="utf-8"))
    return rows


def quantity_of(items: list[Row], sku: str) -> int | None:
    for item in items:
        if item["sku"] == sku:
            return item["quantity"]
    return None  # the untyped version fell off the end here, silently returning None


def total_quantity(items: list[Row]) -> int:
    return sum(item["quantity"] for item in items)
