import pytest
from main import divide_all, load_settings, safe_int


def test_safe_int():
    assert safe_int("7") == 7
    assert safe_int("seven") == 0
    assert safe_int("x", default=-1) == -1


def test_missing_settings_file_gives_defaults(tmp_path):
    assert load_settings(tmp_path / "missing.json") == {}


def test_valid_settings(tmp_path):
    p = tmp_path / "s.json"
    p.write_text('{"theme": "dark"}', encoding="utf-8")
    assert load_settings(p) == {"theme": "dark"}


def test_broken_json_is_reported_with_cause(tmp_path):
    p = tmp_path / "s.json"
    p.write_text('{"theme": }', encoding="utf-8")
    with pytest.raises(ValueError, match="not valid JSON") as info:
        load_settings(p)
    assert info.value.__cause__ is not None


def test_json_list_is_rejected(tmp_path):
    p = tmp_path / "s.json"
    p.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON object"):
        load_settings(p)


def test_else_and_finally():
    assert divide_all([10], 2) == ([5.0], "divided 1 numbers; done")
    assert divide_all([10], 0) == ([], "cannot divide by zero; done")
