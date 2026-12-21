"""A deliberately failing test, to show pytest's failure report.

pytest only collects files named test_*.py, so this file is skipped by
`uv run pytest`. Run it on purpose with:
    uv run pytest chapters/ch12-testing/01-why-test/demo_failing.py
"""

from main import delivery_fee


def test_wrong_expectation():
    expected = {"fee": 30, "free": False}
    actual = {"fee": delivery_fee(200, 7.5), "free": False}
    assert actual == expected
