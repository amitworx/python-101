"""Exercise 2.1: Celsius to Fahrenheit, shown to 1 decimal place."""


def c_to_f(celsius: float) -> float:
    return celsius * 9 / 5 + 32


def describe(celsius: float) -> str:
    return f"{celsius:.1f} °C = {c_to_f(celsius):.1f} °F"


if __name__ == "__main__":
    for c in [-40, 0, 37, 46.5]:
        print(describe(c))
