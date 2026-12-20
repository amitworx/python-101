import pytest
from ex1_clamp import clamp
from ex2_greeter import make_greeter
from ex3_rank import rank
from ex4_stats import stats
from ex5_currency import convert_currency


def test_clamp():
    assert clamp(15, low=0, high=10) == 10
    assert clamp(-3, low=0, high=10) == 0
    assert clamp(5, low=0, high=10) == 5
    with pytest.raises(TypeError):
        clamp(5, 0, 10)
    with pytest.raises(ValueError):
        clamp(5, low=10, high=0)


def test_greeter():
    assert make_greeter("Namaste")("Amit") == "Namaste, Amit!"
    assert make_greeter("Hi", "?")("Jo") == "Hi, Jo?"


def test_rank():
    assert rank([("Ravi", 78), ("Asha", 91), ("Kabir", 78)]) == [
        "1. Asha (91)",
        "2. Kabir (78)",
        "3. Ravi (78)",
    ]


def test_stats():
    assert stats(1, 2, 4) == {"min": 1, "max": 4, "mean": 2.33}
    assert stats(*[10, 20, 25], places=0) == {"min": 10, "max": 25, "mean": 18.0}
    with pytest.raises(ValueError):
        stats()


def test_currency():
    assert convert_currency(100, "usd", "inr") == 8500.0
    assert convert_currency(10, "EUR", "EUR") == 10.0
    with pytest.raises(ValueError):
        convert_currency(1, "USD", "XYZ")
