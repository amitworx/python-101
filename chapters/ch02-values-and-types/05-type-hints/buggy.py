"""Chapter 2.5: a bug that runs fine until it doesn't. mypy finds it without running.

uv run mypy chapters/ch02-values-and-types/05-type-hints/buggy.py
"""


def total_price(price: float, quantity: int) -> float:
    return price * quantity


quantity_text = input("How many? ")  # input() always returns a str
print(total_price(49.0, quantity_text))  # bug: should be int(quantity_text)
