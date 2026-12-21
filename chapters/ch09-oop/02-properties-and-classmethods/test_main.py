from datetime import date

import pytest
from main import Person, Temperature


def test_property_validation():
    t = Temperature(20)
    with pytest.raises(ValueError):
        t.celsius = -500
    assert t.celsius == 20


def test_computed_property_is_read_only():
    t = Temperature(100)
    assert t.fahrenheit == 212
    with pytest.raises(AttributeError):
        t.fahrenheit = 1


def test_alternative_constructor():
    assert Temperature.from_fahrenheit(32).celsius == 0
    assert repr(Temperature.from_fahrenheit(212)) == "Temperature(100.0)"


def test_static_method():
    assert Temperature.is_fever(38.0)
    assert not Temperature.is_fever(37.5)


def test_person_from_record():
    p = Person.from_record("Asha, 1995-06-01")
    assert (p.name, p.born) == ("Asha", date(1995, 6, 1))
    assert p.age >= 31
