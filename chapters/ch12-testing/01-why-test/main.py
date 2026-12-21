"""Chapter 12.1: why test? A function, its tests, and what a failure looks like.

Run it:
    uv run chapters/ch12-testing/01-why-test/main.py
    uv run pytest chapters/ch12-testing/01-why-test
"""


def delivery_fee(order_total: float, distance_km: float) -> float:
    """Free delivery for orders of 500 or more within 10 km; otherwise 30 + 5/km beyond 3 km."""
    if order_total < 0 or distance_km < 0:
        raise ValueError("total and distance can't be negative")
    if order_total >= 500 and distance_km <= 10:
        return 0.0
    extra_km = max(0.0, distance_km - 3)
    return round(30 + 5 * extra_km, 2)


def main() -> None:
    for total, km in [(650, 4), (650, 12), (200, 2), (200, 7.5)]:
        print(f"order {total:>4}, {km:>4} km → fee {delivery_fee(total, km):>6.2f}")


if __name__ == "__main__":
    main()
