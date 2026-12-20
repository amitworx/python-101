"""Chapter 4.3: frozendict, a read-only dictionary (Python 3.15+).

Run it (needs Python 3.15 or newer):
    uv run chapters/ch04-collections/03-dictionaries/frozen_315.py
"""

DEFAULT_PRICES = frozendict(tea=20, coffee=40)  # cannot be changed by mistake


def with_discount(prices: frozendict, percent: int) -> frozendict:
    """You can't change a frozendict, but you can build a new one."""
    return frozendict(
        {item: price * (100 - percent) // 100 for item, price in prices.items()}
    )


def main() -> None:
    print(DEFAULT_PRICES["tea"])
    try:
        DEFAULT_PRICES["tea"] = 5  # type: ignore[index]
    except TypeError as error:
        print("TypeError:", error)
    print(with_discount(DEFAULT_PRICES, 10))
    cache = {DEFAULT_PRICES: "menu v1"}  # hashable, so it can be a key
    print(cache[frozendict(coffee=40, tea=20)])


if __name__ == "__main__":
    main()
