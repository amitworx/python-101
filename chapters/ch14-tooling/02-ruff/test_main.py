from main import MESSY, fix_and_format, lint


def test_lint_finds_problems():
    codes = {line.split(" ")[1] for line in lint(MESSY)}
    assert {"F401", "B006", "F841", "UP035"} <= codes


def test_fix_and_format():
    fixed = fix_and_format(MESSY)
    assert "import os" not in fixed
    assert "list[float]" in fixed
    assert "total += numbers[i]" in fixed


def test_clean_code_has_no_problems():
    assert lint("def add(a: int, b: int) -> int:\n    return a + b\n") == []
