"""Chapter 13.5: a small module kept clean under `mypy --strict` — CI checks it on every push.

uv run mypy --strict chapters/ch13-typing/05-type-checking-in-ci/inventory.py
"""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Self, TypedDict


class ItemRow(TypedDict):
    sku: str
    name: str
    quantity: int
    reorder_at: int


@dataclass(frozen=True, slots=True)
class Item:
    sku: str
    name: str
    quantity: int
    reorder_at: int

    @classmethod
    def from_row(cls, row: ItemRow) -> Self:
        return cls(row["sku"], row["name"], row["quantity"], row["reorder_at"])

    @property
    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_at


class Inventory:
    def __init__(self, items: list[Item]) -> None:
        self._by_sku = {item.sku: item for item in items}

    @classmethod
    def load(cls, path: Path) -> Self:
        rows: list[ItemRow] = json.loads(path.read_text(encoding="utf-8"))
        return cls([Item.from_row(row) for row in rows])

    def get(self, sku: str) -> Item | None:
        return self._by_sku.get(sku)

    def low_stock(self) -> Iterator[Item]:
        return (item for item in self._by_sku.values() if item.needs_reorder)

    def quantity_of(self, sku: str) -> int:
        item = self.get(sku)
        # Without this check, mypy reports that "None" has no attribute "quantity".
        if item is None:
            return 0
        return item.quantity


if __name__ == "__main__":
    stock = Inventory([Item("A1", "Pens", 3, 10), Item("B2", "Paper", 40, 20)])
    print([item.name for item in stock.low_stock()], stock.quantity_of("ZZ"))
