"""Chapter 5.5: docstrings and typed signatures.

Run it:
    uv run chapters/ch05-functions/05-docstrings-and-signatures/main.py
"""

import inspect


def emi(principal: float, annual_rate_percent: float, months: int) -> float:
    """Return the equal monthly instalment (EMI) for a loan.

    Uses the standard formula P * r * (1 + r)**n / ((1 + r)**n - 1),
    where r is the monthly interest rate as a fraction.

    Args:
        principal: Amount borrowed.
        annual_rate_percent: Yearly interest rate, e.g. 9.5 for 9.5%.
        months: Number of monthly payments. Must be at least 1.

    Returns:
        The monthly payment, rounded to 2 decimal places.

    Raises:
        ValueError: If months is less than 1 or principal is negative.

    Examples:
        >>> emi(100_000, 12, 12)
        8884.88
        >>> emi(1200, 0, 12)
        100.0
    """
    if months < 1 or principal < 0:
        raise ValueError("months must be >= 1 and principal >= 0")
    r = annual_rate_percent / 12 / 100
    if r == 0:
        return round(principal / months, 2)
    factor = (1 + r) ** months
    return round(principal * r * factor / (factor - 1), 2)


def main() -> None:
    print(emi(500_000, 9.5, 60))
    print("Signature:", inspect.signature(emi))
    print("First docstring line:", emi.__doc__.splitlines()[0])
    print("Annotations:", emi.__annotations__)
    help(emi)


if __name__ == "__main__":
    main()
