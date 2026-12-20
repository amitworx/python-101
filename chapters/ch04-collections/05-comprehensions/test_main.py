import sys

import pytest
from main import flatten, labels, passed, squares, word_lengths


def test_squares():
    assert squares(4) == [1, 4, 9, 16]


def test_passed_and_labels():
    marks = {"A": 91, "B": 35}
    assert passed(marks) == ["A"]
    assert labels(marks) == {"A": "pass", "B": "fail"}


def test_word_lengths():
    assert word_lengths("a bb cc ddd") == {1, 2, 3}


def test_flatten():
    assert flatten([[1, 2], [], [3]]) == [1, 2, 3]


@pytest.mark.skipif(sys.version_info < (3, 15), reason="PEP 798 is new in 3.15")
def test_unpacking_in_comprehensions():
    import unpacking_315

    assert unpacking_315.flatten([[1, 2], [3]]) == [1, 2, 3]
    assert unpacking_315.merge_all([{"a": 1}, {"b": 2}, {"a": 3}]) == {"a": 3, "b": 2}
