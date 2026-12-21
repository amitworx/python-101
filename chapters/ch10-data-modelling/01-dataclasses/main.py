"""Chapter 10.1: dataclasses — classes for data, without the boilerplate.

Run it:
    uv run chapters/ch10-data-modelling/01-dataclasses/main.py
"""

from dataclasses import asdict, dataclass, field, replace
from datetime import date


@dataclass
class Product:
    name: str
    price: float
    tags: list[str] = field(default_factory=list)  # a fresh list for each product
    in_stock: bool = True

    def price_with_tax(self, rate: float = 18.0) -> float:
        return round(self.price * (1 + rate / 100), 2)


@dataclass(frozen=True, slots=True)
class Point:
    """frozen: can't be changed after creation (and is hashable). slots: smaller and faster."""

    x: float
    y: float

    def distance_to(self, other: Point) -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


@dataclass(order=True)
class Task:
    priority: int
    title: str = field(compare=False)  # sort by priority only
    due: date | None = field(default=None, compare=False)

    def __post_init__(self) -> None:
        """Runs after the generated __init__: the place for checks."""
        if not 1 <= self.priority <= 5:
            raise ValueError("priority must be 1 to 5")
        self.title = self.title.strip()


def main() -> None:
    p = Product("Keyboard", 1499, ["usb", "wired"])
    print(p)  # a useful __repr__ for free
    print(p == Product("Keyboard", 1499, ["usb", "wired"]))  # __eq__ for free
    print(p.price_with_tax(), asdict(p))
    cheaper = replace(p, price=999)  # a modified copy
    print(cheaper.price, p.price)

    a, b = Point(0, 0), Point(3, 4)
    print(a.distance_to(b), {a, b, Point(0, 0)})
    try:
        a.x = 10  # type: ignore[misc]
    except AttributeError as error:
        print(type(error).__name__ + ":", error)

    tasks = [Task(3, "  write tests "), Task(1, "fix login bug"), Task(2, "review PR")]
    print([t.title for t in sorted(tasks)])


if __name__ == "__main__":
    main()
