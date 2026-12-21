"""Chapter 9.4: dunder (double underscore) methods make your objects feel built in.

Run it:
    uv run chapters/ch09-oop/04-dunder-methods/main.py
"""

from collections.abc import Iterator
from functools import total_ordering


@total_ordering
class Money:
    def __init__(self, amount: float, currency: str = "INR") -> None:
        self.amount = round(amount, 2)
        self.currency = currency

    def __repr__(self) -> str:  # for developers: unambiguous
        return f"Money({self.amount!r}, {self.currency!r})"

    def __str__(self) -> str:  # for users: friendly
        symbol = {"INR": "₹", "USD": "$", "EUR": "€"}.get(
            self.currency, self.currency + " "
        )
        return f"{symbol}{self.amount:,.2f}"

    def _check(self, other: object) -> None:
        if not isinstance(other, Money):
            raise TypeError(f"expected Money, got {type(other).__name__}")
        if other.currency != self.currency:
            raise ValueError(f"can't mix {self.currency} and {other.currency}")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other: Money) -> bool:
        self._check(other)
        return self.amount < other.amount

    def __hash__(self) -> int:
        return hash((self.amount, self.currency))

    def __add__(self, other: Money) -> Money:
        self._check(other)
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, factor: float) -> Money:
        return Money(self.amount * factor, self.currency)

    __rmul__ = __mul__  # so 3 * money works as well as money * 3

    def __bool__(self) -> bool:
        return self.amount != 0


class Playlist:
    def __init__(self, name: str, songs: list[str] | None = None) -> None:
        self.name = name
        self._songs = list(songs or [])

    def __len__(self) -> int:
        return len(self._songs)

    def __getitem__(self, index: int) -> str:
        return self._songs[index]

    def __iter__(self) -> Iterator[str]:
        return iter(self._songs)

    def __contains__(self, song: str) -> bool:
        return song.casefold() in (s.casefold() for s in self._songs)

    def __repr__(self) -> str:
        return f"Playlist({self.name!r}, {len(self)} songs)"


def main() -> None:
    price = Money(1499)
    print(repr(price), "|", price)
    total = price * 2 + Money(250.5)
    print(total, total > price, sorted([Money(5), Money(1), Money(3)]))
    print(sum([Money(10), Money(20)], Money(0)))
    print(bool(Money(0)), Money(1, "USD") == Money(1, "USD"), {Money(1), Money(1)})
    try:
        Money(1) + Money(1, "USD")
    except ValueError as error:
        print("ValueError:", error)

    road_trip = Playlist("Road trip", ["Kesariya", "Bohemian Rhapsody", "Levitating"])
    print(road_trip, len(road_trip), road_trip[0], road_trip[-1])
    print("levitating" in road_trip)
    for number, song in enumerate(road_trip, 1):
        print(number, song)


if __name__ == "__main__":
    main()
