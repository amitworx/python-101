import json

import pytest
from main import DATA, load_json, read_students, save_json, write_report


def test_read_students_handles_quotes_and_blanks():
    students = read_students(DATA)
    assert [s["name"] for s in students] == ["Asha", "Ravi", "Meera, K."]
    assert students[1]["science"] is None
    assert students[0]["maths"] == 91


def test_write_report(tmp_path):
    path = tmp_path / "r.csv"
    write_report(path, read_students(DATA))
    assert path.read_text(encoding="utf-8").splitlines() == [
        "name,average",
        "Asha,89.5",
        "Ravi,78.0",
        '"Meera, K.",88.5',
    ]


def test_json_round_trip(tmp_path):
    data = {"name": "नमस्ते", "tags": ["a"], "ok": True, "none": None}
    path = tmp_path / "d.json"
    save_json(path, data)
    assert load_json(path) == data
    assert "नमस्ते" in path.read_text(encoding="utf-8")


def test_json_turns_tuples_into_lists_and_keys_into_strings():
    assert json.loads(json.dumps({1: (2, 3)})) == {"1": [2, 3]}


def test_json_rejects_sets():
    with pytest.raises(TypeError):
        json.dumps({1, 2})
