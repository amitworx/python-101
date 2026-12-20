"""Chapter 3.1: making decisions with if, elif and else.

Run it:
    uv run chapters/ch03-control-flow/01-if-elif-else/main.py
"""


def grade(marks: int) -> str:
    """Turn marks out of 100 into a letter grade. Checks run top to bottom."""
    if not 0 <= marks <= 100:
        raise ValueError(f"marks must be 0 to 100, got {marks}")
    if marks >= 90:
        return "A"
    elif marks >= 75:
        return "B"
    elif marks >= 60:
        return "C"
    elif marks >= 40:
        return "D"
    else:
        return "F"


def shipping_cost(order_total: float, is_member: bool) -> float:
    """Members always ship free; others ship free from 499, else pay 49."""
    if is_member or order_total >= 499:
        return 0.0
    return 49.0


def is_leap_year(year: int) -> bool:
    """Every 4th year, except centuries, except every 400th year."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def ticket_label(age: int) -> str:
    """A conditional expression: one value or another in a single line."""
    return "child" if age < 12 else "adult"


def main() -> None:
    for marks in (95, 80, 62, 45, 12):
        print(f"{marks:>3} marks -> grade {grade(marks)}")
    print("Shipping on 300 (guest):", shipping_cost(300, is_member=False))
    print("Shipping on 300 (member):", shipping_cost(300, is_member=True))
    for year in (1900, 2000, 2024, 2027):
        print(year, "leap" if is_leap_year(year) else "not leap")
    print("Age 9:", ticket_label(9), "| Age 30:", ticket_label(30))


if __name__ == "__main__":
    main()
