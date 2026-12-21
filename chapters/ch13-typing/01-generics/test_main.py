from pathlib import Path

import pytest
from main import Result, Stack, first, group_by, parse_int, swap, total
from mypy import api

HERE = Path(__file__).parent


def mypy(*files: str) -> tuple[int, str]:
    out, _, status = api.run(
        [*(str(HERE / f) for f in files), "--strict", "--no-incremental"]
    )
    return status, out


def test_runtime_behaviour():
    assert first("xyz") == "x"
    with pytest.raises(IndexError):
        first([])
    assert group_by([1, 2, 3, 4], key=lambda n: n % 2) == {1: [1, 3], 0: [2, 4]}
    assert total([1, 2], start=10) == 13
    s: Stack[int] = Stack()
    s.push(1)
    assert s.pop() == 1 and s.peek() is None
    assert swap((1, 2)) == (2, 1)
    assert parse_int("7") == Result(value=7) and not parse_int("x").ok


def test_main_passes_strict_mypy():
    status, out = mypy("main.py")
    assert status == 0, out


def test_mypy_finds_the_three_mistakes():
    status, out = mypy("mistakes.py")
    assert status == 1
    assert "Found 3 errors" in out
    assert (
        'Argument 1 to "push" of "Stack" has incompatible type "str"; expected "int"'
        in out
    )
