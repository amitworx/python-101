import itertools

import pytest
from main import Countdown, CountdownIterator, what_a_for_loop_does


def test_countdown_is_reusable():
    c = Countdown(3)
    assert list(c) == [3, 2, 1] and list(c) == [3, 2, 1]


def test_iterator_is_exhausted_after_one_pass():
    it = CountdownIterator(2)
    assert list(it) == [2, 1] and list(it) == []
    with pytest.raises(StopIteration):
        next(it)


def test_manual_loop():
    assert what_a_for_loop_does(["a", "b"]) == ["A", "B"]


def test_itertools_examples():
    assert list(itertools.pairwise([1, 3, 6])) == [(1, 3), (3, 6)]
    assert list(itertools.batched(range(5), 2, strict=False)) == [(0, 1), (2, 3), (4,)]
    assert list(itertools.accumulate([1, 2, 3])) == [1, 3, 6]
