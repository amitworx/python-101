"""Chapter 2.1: numbers — int, float and Decimal.

Run it:
    uv run chapters/ch02-values-and-types/01-numbers/main.py
"""

import math
from decimal import ROUND_HALF_UP, Decimal


def average(values: list[float]) -> float:
    """Arithmetic mean of a non-empty list of numbers."""
    return sum(values) / len(values)


def split_minutes(total_minutes: int) -> tuple[int, int]:
    """Turn 135 minutes into (2, 15): whole hours and minutes left over."""
    return total_minutes // 60, total_minutes % 60


def money(amount: str) -> Decimal:
    """Exact money value rounded to 2 places, the way shops round (half up)."""
    return Decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def main() -> None:
    # Whole numbers (int) have no size limit.
    population = 1_428_627_663  # underscores make big numbers readable
    print("Population:", population)
    print("2 ** 100 =", 2**100)

    # Division always gives a float; // and % give whole parts.
    print("7 / 2  =", 7 / 2)
    print("7 // 2 =", 7 // 2)
    print("7 % 2  =", 7 % 2)
    print("135 minutes =", split_minutes(135), "(hours, minutes)")

    # Floats are binary approximations.
    print("0.1 + 0.2 =", 0.1 + 0.2)
    print("0.1 + 0.2 == 0.3 ?", 0.1 + 0.2 == 0.3)
    print("isclose?", math.isclose(0.1 + 0.2, 0.3))

    # round() uses "banker's rounding": halves go to the even neighbour.
    print("round(2.5) =", round(2.5), "  round(3.5) =", round(3.5))

    # Decimal is exact for money.
    print("Decimal sum =", Decimal("0.1") + Decimal("0.2"))
    print("money('2.675') =", money("2.675"))

    print("Average mark:", average([72, 85.5, 90]))


if __name__ == "__main__":
    main()
