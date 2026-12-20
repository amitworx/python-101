"""Chapter 5.4: functions as values, lambdas, sorted with key, map and filter.

Run it:
    uv run chapters/ch05-functions/04-lambdas-and-sorting/main.py
"""

from collections.abc import Callable
from operator import itemgetter

PRODUCTS = [
    {"name": "Keyboard", "price": 1499, "rating": 4.4},
    {"name": "Mouse", "price": 649, "rating": 4.6},
    {"name": "Monitor", "price": 18990, "rating": 4.4},
    {"name": "Webcam", "price": 2999, "rating": 3.9},
]


def apply_twice(func: Callable[[int], int], value: int) -> int:
    """A higher-order function: it takes another function as an argument."""
    return func(func(value))


def cheapest_first(products: list[dict]) -> list[str]:
    return [p["name"] for p in sorted(products, key=lambda p: p["price"])]


def best_rated(products: list[dict]) -> list[str]:
    """Sort by rating (high first), then by price (low first) to break ties."""
    ordered = sorted(products, key=lambda p: (-p["rating"], p["price"]))
    return [p["name"] for p in ordered]


def names_by_length(names: list[str]) -> list[str]:
    return sorted(names, key=len)


def main() -> None:
    print(apply_twice(lambda x: x * 3, 5))
    print(cheapest_first(PRODUCTS))
    print(best_rated(PRODUCTS))
    print(names_by_length(["Meera", "Al", "Kabir", "Jo"]))
    print(sorted(["banana", "Apple", "cherry"]))
    print(sorted(["banana", "Apple", "cherry"], key=str.lower))
    print(max(PRODUCTS, key=itemgetter("price"))["name"])

    prices = [p["price"] for p in PRODUCTS]
    print(list(map(lambda p: p * 0.9, prices)))  # map: transform each item
    print([p * 0.9 for p in prices])  # the same, as a comprehension
    print(list(filter(lambda p: p < 2000, prices)))  # filter: keep some items
    print([p for p in prices if p < 2000])


if __name__ == "__main__":
    main()
