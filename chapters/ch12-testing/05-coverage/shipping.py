"""Chapter 12.5: a function with many branches, to measure coverage on.

Run the coverage report:
    uv run pytest chapters/ch12-testing/05-coverage --cov=shipping --cov-branch --cov-report=term-missing
"""


def shipping_cost(weight_kg: float, zone: str, express: bool = False) -> float:
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    rates = {"local": 40, "national": 80, "international": 900}
    if zone not in rates:
        raise ValueError(f"unknown zone: {zone}")
    cost = rates[zone]
    if weight_kg > 1:
        cost += (weight_kg - 1) * rates[zone] * 0.5
    if express:
        if zone == "international":
            raise ValueError("no express for international")
        cost *= 2
    return round(cost, 2)
