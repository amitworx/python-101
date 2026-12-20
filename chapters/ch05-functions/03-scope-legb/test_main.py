import pytest
from main import TAX_RATE, make_counter, make_multiplier, shadowing_demo, with_tax


def test_global_read():
    assert with_tax(100) == pytest.approx(118)


def test_local_shadow_does_not_change_global():
    assert shadowing_demo() == "inside: 5"
    assert TAX_RATE == 18


def test_counters_are_independent():
    a, b = make_counter(), make_counter()
    assert [a(), a(), a()] == [1, 2, 3]
    assert b() == 1


def test_multiplier():
    assert make_multiplier(4)(2.5) == 10


def test_unbound_local_error():
    total = 0

    def broken():
        total += 1  # noqa: F823, F841  assignment makes `total` local, so reading it fails

    with pytest.raises(UnboundLocalError):
        broken()
