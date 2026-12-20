"""Exercise 2.3: add 0.1 ten times with float and with Decimal."""

from decimal import Decimal


def add_tenths_float() -> float:
    total = 0.0
    for _ in range(10):
        total += 0.1
    return total


def add_tenths_decimal() -> Decimal:
    total = Decimal("0")
    for _ in range(10):
        total += Decimal("0.1")
    return total


if __name__ == "__main__":
    print("float  :", add_tenths_float())  # 0.9999999999999999
    print("Decimal:", add_tenths_decimal())  # 1.0
