from main import CALLS, cube, describe, fib, product, slow_square, square


def test_fib_cached():
    assert fib(80) == 23416728348467685
    assert fib.cache_info().hits > 0


def test_lru_cache_only_calls_once():
    slow_square.cache_clear()
    CALLS["slow_square"] = 0
    assert slow_square(3) == slow_square(3) == 9
    assert CALLS["slow_square"] == 1


def test_partial_and_reduce():
    assert square(5) == 25 and cube(3) == 27
    assert product([]) == 1 and product([2, 3]) == 6


def test_singledispatch():
    assert describe(-123) == "an integer with 3 digit(s)"
    assert describe([1]) == "a list of 1 item(s)"
    assert describe(1.5) == "something: 1.5"
