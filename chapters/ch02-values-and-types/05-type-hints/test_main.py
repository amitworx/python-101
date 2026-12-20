from pathlib import Path

from main import greet, percentage, top_student
from mypy import api

HERE = Path(__file__).parent


def test_functions_behave():
    assert percentage(45, 60) == 75.0
    assert top_student({"A": 1, "B": 3}) == "B"
    assert top_student({}) is None
    assert greet("Amit", 2) == "Hello, Amit! Hello, Amit!"


def test_mypy_accepts_main():
    _, _, status = api.run([str(HERE / "main.py"), "--no-incremental"])
    assert status == 0


def test_mypy_catches_the_bug():
    report, _, status = api.run([str(HERE / "buggy.py"), "--no-incremental"])
    assert status == 1
    assert 'incompatible type "str"; expected "int"' in report
