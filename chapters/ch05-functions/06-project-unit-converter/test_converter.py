import doctest

import converter
import pytest
from converter import convert, describe, units


def test_doctests():
    assert doctest.testmod(converter).failed == 0


@pytest.mark.parametrize(
    ("value", "src", "dst", "expected"),
    [
        (1, "km", "m", 1000),
        (5, "km", "mi", 3.10686),
        (12, "in", "ft", 1),
        (1, "lb", "g", 453.59237),
        (2, "l", "ml", 2000),
        (212, "f", "c", 100),
        (0, "c", "k", 273.15),
        (-40, "c", "f", -40),
    ],
)
def test_conversions(value, src, dst, expected):
    assert convert(value, src, dst) == pytest.approx(expected, rel=1e-5)


def test_case_insensitive():
    assert convert(1, "KM", "M") == 1000


def test_unknown_unit():
    with pytest.raises(ValueError, match="unknown unit 'parsec'"):
        convert(1, "parsec", "m")


def test_wrong_dimension():
    with pytest.raises(ValueError, match="can't convert length"):
        convert(1, "m", "kg")
    with pytest.raises(ValueError, match="can't convert temperature"):
        convert(1, "c", "m")


def test_round_trip_for_every_pair():
    for a in units():
        for b in units():
            try:
                there = convert(12.5, a, b)
            except ValueError:
                continue
            assert convert(there, b, a) == pytest.approx(12.5)


def test_describe():
    assert describe(5, "km", "mi") == "5 km = 3.11 mi"
