"""Exercise 2.5: everyone pays a round amount; the surplus becomes extra tip."""

from decimal import ROUND_CEILING, Decimal


def round_up_share(
    total: Decimal, people: int, step: Decimal = Decimal("10")
) -> tuple[Decimal, Decimal]:
    """Return (each person's share rounded up to `step`, the extra collected)."""
    exact = total / people
    share = (exact / step).to_integral_value(rounding=ROUND_CEILING) * step
    return share, share * people - total


if __name__ == "__main__":
    share, extra = round_up_share(Decimal("2695.00"), 3)
    print(f"Each pays {share:,.2f}; extra tip {extra:,.2f}")
