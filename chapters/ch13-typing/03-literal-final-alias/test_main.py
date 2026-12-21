from pathlib import Path

import pytest
from main import UserId, level_number, message, parse, shout_all
from mypy import api

HERE = Path(__file__).parent


def test_runtime():
    assert message("assistant", "x") == {"role": "assistant", "content": "x"}
    assert level_number("warning") == 30
    assert UserId(5) == 5  # NewType costs nothing at runtime
    assert shout_all(["x"]) == ["X"] and shout_all([1]) == []
    assert parse("2.5", as_number=True) == 2.5 and parse(" a ") == "a"


def test_assert_never_raises_at_runtime_for_bad_values():
    with pytest.raises(AssertionError):
        level_number("critical")  # type: ignore[arg-type]


def test_mypy():
    out, _, status = api.run([str(HERE / "main.py"), "--strict", "--no-incremental"])
    assert status == 0, out
    out, _, status = api.run(
        [str(HERE / "mistakes.py"), "--strict", "--no-incremental"]
    )
    assert "Found 4 errors" in out
    assert 'Argument 1 to "message" has incompatible type "Literal[\'admin\']"' in out
    assert 'Cannot assign to final name "MAX_TOKENS"' in out
