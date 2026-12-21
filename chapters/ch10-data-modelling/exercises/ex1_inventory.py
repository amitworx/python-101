"""Exercise 10.1: an inventory item dataclass, sorted by stock value."""

from dataclasses import dataclass, field


@dataclass(slots=True)
class Item:
    sku: str
    name: str
    unit_price: float
    quantity: int = 0
    locations: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.unit_price < 0 or self.quantity < 0:
            raise ValueError("price and quantity can't be negative")

    @property
    def stock_value(self) -> float:
        return round(self.unit_price * self.quantity, 2)


def by_value(items: list[Item]) -> list[Item]:
    """Most valuable stock first."""
    return sorted(items, key=lambda item: item.stock_value, reverse=True)


if __name__ == "__main__":
    stock = [
        Item("K1", "Keyboard", 1499, 10),
        Item("M1", "Mouse", 499, 50),
        Item("C1", "Cable", 99),
    ]
    for item in by_value(stock):
        print(f"{item.name:<10} {item.stock_value:>10,.2f}")
