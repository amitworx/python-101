"""Chapter 13.5: the 'before' version — untyped. Plain mypy says nothing; --strict reports 4 problems."""

import json


def load(path):
    return json.loads(open(path).read())


def quantity_of(items, sku):
    for item in items:
        if item["sku"] == sku:
            return item["quantity"]


def total_quantity(items) -> int:
    return sum(quantity_of(items, i["sku"]) for i in items)
