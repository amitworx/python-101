"""Chapter 2.6 mini project: a tip and bill splitter.

Splits a restaurant bill plus tip between friends, in exact money, so the
shares always add up to the total (no paisa or cent goes missing).

Run it:
    uv run chapters/ch02-values-and-types/06-project-bill-splitter/main.py
"""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def parse_amount(text: str) -> Decimal:
    """Turn user text such as ' 1,250.50 ' into Decimal('1250.50')."""
    cleaned = text.strip().replace(",", "")
    try:
        amount = Decimal(cleaned)
    except ArithmeticError:
        raise ValueError(f"{text!r} is not a number") from None
    if amount < 0:
        raise ValueError("amount cannot be negative")
    return amount


def total_with_tip(bill: Decimal, tip_percent: Decimal) -> Decimal:
    """Bill plus tip, rounded to 2 places."""
    total = bill * (1 + tip_percent / 100)
    return total.quantize(CENT, rounding=ROUND_HALF_UP)


def split(total: Decimal, people: int) -> list[Decimal]:
    """Share a total fairly: everyone pays the same, the first few pay 1 cent more."""
    if people < 1:
        raise ValueError("need at least one person")
    cents = int(total / CENT)
    base, extra = divmod(cents, people)
    return [(base + (1 if i < extra else 0)) * CENT for i in range(people)]


def summary(bill: Decimal, tip_percent: Decimal, people: int) -> str:
    total = total_with_tip(bill, tip_percent)
    shares = split(total, people)
    rows = [("Bill", bill), (f"Tip ({tip_percent}%)", total - bill), ("Total", total)]
    rows += [(f"Person {i}", share) for i, share in enumerate(shares, 1)]
    lines = [f"{label:<12}: {amount:>10,.2f}" for label, amount in rows]
    return "\n".join(lines)


def main() -> None:
    bill = parse_amount(input("Bill amount: "))
    tip = parse_amount(input("Tip percent: "))
    people = int(input("How many people? "))
    print(summary(bill, tip, people))


if __name__ == "__main__":
    main()
