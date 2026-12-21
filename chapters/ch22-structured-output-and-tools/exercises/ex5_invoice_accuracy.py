"""Exercise 5: measure an extractor field by field against invoices checked by hand."""

from collections import Counter
from typing import Any

FIELDS = [
    "vendor",
    "vendor_gstin",
    "invoice_number",
    "issued",
    "due",
    "subtotal",
    "tax",
    "total",
]


def normalise(value: Any) -> str:
    """Compare meaning, not formatting: ' CloudNest ' == 'cloudnest', 3064.460 == 3064.46."""
    if value is None:
        return ""
    text = str(value).strip().lower()
    try:
        return str(float(text.replace(",", "")))
    except ValueError:
        return " ".join(text.split())


def compare(expected: dict[str, Any], got: dict[str, Any]) -> dict[str, bool]:
    fields = {f: normalise(expected.get(f)) == normalise(got.get(f)) for f in FIELDS}
    fields["item_count"] = len(expected.get("items", [])) == len(got.get("items", []))
    return fields


def field_accuracy(
    pairs: list[tuple[dict[str, Any], dict[str, Any]]],
) -> dict[str, float]:
    right: Counter[str] = Counter()
    for expected, got in pairs:
        right.update(f for f, ok in compare(expected, got).items() if ok)
    return {f: right[f] / len(pairs) for f in [*FIELDS, "item_count"]}
