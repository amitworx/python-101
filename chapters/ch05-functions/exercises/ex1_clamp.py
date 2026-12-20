"""Exercise 5.1: keep a value between two limits; limits must be named."""


def clamp(value: float, *, low: float, high: float) -> float:
    if low > high:
        raise ValueError("low must not be greater than high")
    return max(low, min(value, high))
