from datetime import date

import pytest
from ex1_textkit_extra import sentence_count
from ex2_age import age_report
from ex3_password import make_password
from ex4_defaultdict import word_index
from ex5_todo_clear import clear_finished, todo


def test_sentence_count():
    assert sentence_count("Hi. How are you?! Fine...") == 3
    assert sentence_count("") == 0


def test_age_report():
    assert (
        age_report(date(2000, 1, 1), date(2027, 1, 1))
        == "You are 9,862 days old and were born on a Saturday."
    )


def test_password():
    pw = make_password(20)
    assert len(pw) == 20
    assert any(c.isdigit() for c in pw) and any(c.isupper() for c in pw)
    assert make_password() != make_password()
    with pytest.raises(ValueError):
        make_password(4)


def test_word_index():
    assert word_index(["The cat.", "the dog", "A cat!"]) == {
        "a": [3],
        "cat": [1, 3],
        "dog": [2],
        "the": [1, 2],
    }


def test_clear_finished(tmp_path):
    path = tmp_path / "t.json"
    todo.save(path, [{"id": 1, "done": True}, {"id": 2, "done": False}])
    assert clear_finished(path) == 1
    assert todo.load(path) == [{"id": 2, "done": False}]
