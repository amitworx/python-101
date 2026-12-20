"""Chapter 5.1: defining and calling functions.

Run it:
    uv run chapters/ch05-functions/01-defining-functions/main.py
"""


def bmi(weight_kg: float, height_m: float) -> float:
    """Body-mass index: weight divided by height squared."""
    return weight_kg / height_m**2


def bmi_category(value: float) -> str:
    if value < 18.5:
        return "underweight"
    if value < 25:
        return "healthy"
    if value < 30:
        return "overweight"
    return "obese"


def describe_bmi(weight_kg: float, height_m: float) -> str:
    """Small functions combine into bigger ones."""
    value = bmi(weight_kg, height_m)
    return f"BMI {value:.1f} ({bmi_category(value)})"


def print_banner(title: str) -> None:
    """A function that does something but returns nothing (None)."""
    line = "=" * (len(title) + 4)
    print(line)
    print(f"| {title} |")
    print(line)


def main() -> None:
    print_banner("Health check")
    print(describe_bmi(68, 1.75))
    result = print_banner("x")
    print("print_banner returned:", result)


if __name__ == "__main__":
    main()
