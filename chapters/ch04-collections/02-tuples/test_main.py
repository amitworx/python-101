import pytest
from main import first_and_rest, min_max_avg


def test_min_max_avg():
    assert min_max_avg([1, 2, 3, 6]) == (1, 6, 3.0)


def test_first_and_rest():
    assert first_and_rest(["a", "b", "c"]) == ("a", ["b", "c"])
    assert first_and_rest(["a"]) == ("a", [])


def test_unpacking_needs_matching_count():
    with pytest.raises(ValueError):
        first, second = (1, 2, 3)  # noqa: F841


def test_tuples_are_immutable_and_hashable():
    t = (1, 2)
    with pytest.raises(TypeError):
        t[0] = 5
    assert {t: "ok"}[(1, 2)] == "ok"
