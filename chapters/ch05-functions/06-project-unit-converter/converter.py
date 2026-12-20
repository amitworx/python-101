"""Chapter 5.6 mini project: a small unit-converter library.

Import it from other code:
    from converter import convert
    convert(5, "km", "mi")
Or run the demo:
    uv run chapters/ch05-functions/06-project-unit-converter/converter.py
"""

from collections.abc import Callable

# Each unit maps to (dimension, factor to the base unit of that dimension).
LINEAR_UNITS: dict[str, tuple[str, float]] = {
    "mm": ("length", 0.001),
    "cm": ("length", 0.01),
    "m": ("length", 1.0),
    "km": ("length", 1000.0),
    "in": ("length", 0.0254),
    "ft": ("length", 0.3048),
    "mi": ("length", 1609.344),
    "g": ("mass", 0.001),
    "kg": ("mass", 1.0),
    "lb": ("mass", 0.45359237),
    "ml": ("volume", 0.001),
    "l": ("volume", 1.0),
}

# Temperatures aren't a simple multiply, so each unit gets two functions:
# one to convert TO Celsius and one to convert FROM Celsius.
TEMPERATURE: dict[str, tuple[Callable[[float], float], Callable[[float], float]]] = {
    "c": (lambda c: c, lambda c: c),
    "f": (lambda f: (f - 32) * 5 / 9, lambda c: c * 9 / 5 + 32),
    "k": (lambda k: k - 273.15, lambda c: c + 273.15),
}


def units() -> list[str]:
    """Every unit the converter understands."""
    return sorted([*LINEAR_UNITS, *TEMPERATURE])


def kind(unit: str) -> str:
    """What a unit measures: 'length', 'mass', 'volume' or 'temperature'."""
    if unit in TEMPERATURE:
        return "temperature"
    if unit in LINEAR_UNITS:
        return LINEAR_UNITS[unit][0]
    raise ValueError(f"unknown unit {unit!r}; try one of {', '.join(units())}")


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert `value` between two units of the same kind.

    >>> convert(1, "km", "m")
    1000.0
    >>> round(convert(100, "c", "f"), 1)
    212.0
    """
    src, dst = from_unit.lower(), to_unit.lower()
    src_kind, dst_kind = kind(src), kind(dst)
    if src_kind != dst_kind:
        raise ValueError(f"can't convert {src_kind} ({src}) to {dst_kind} ({dst})")
    if src_kind == "temperature":
        to_celsius, _ = TEMPERATURE[src]
        _, from_celsius = TEMPERATURE[dst]
        return from_celsius(to_celsius(value))
    return value * LINEAR_UNITS[src][1] / LINEAR_UNITS[dst][1]


def describe(value: float, from_unit: str, to_unit: str, places: int = 2) -> str:
    result = convert(value, from_unit, to_unit)
    return f"{value:g} {from_unit} = {result:,.{places}f} {to_unit}"


if __name__ == "__main__":
    for args in [
        (5, "km", "mi"),
        (6, "ft", "cm"),
        (70, "kg", "lb"),
        (37, "c", "f"),
        (0, "k", "c"),
    ]:
        print(describe(*args))
