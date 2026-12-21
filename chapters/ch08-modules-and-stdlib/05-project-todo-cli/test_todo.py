import json
from datetime import date

import pytest
from todo import build_parser, format_tasks, main, next_id

DAY = date(2027, 1, 15)


def run(tmp_path, *args):
    return main(["--file", str(tmp_path / "t.json"), *args], today=DAY)


def test_add_list_done_remove(tmp_path, capsys):
    assert run(tmp_path, "add", "Buy milk") == 0
    assert run(tmp_path, "add", "Pay rent", "-p", "high") == 0
    assert run(tmp_path, "add", "Read", "--priority", "low") == 0
    capsys.readouterr()
    run(tmp_path, "list")
    assert capsys.readouterr().out.splitlines() == [
        "[ ]   2 !! Pay rent",
        "[ ]   1    Buy milk",
        "[ ]   3  . Read",
    ]
    run(tmp_path, "done", "2")
    run(tmp_path, "remove", "3")
    capsys.readouterr()
    run(tmp_path, "list", "--all")
    assert capsys.readouterr().out.splitlines() == [
        "[ ]   1    Buy milk",
        "[x]   2 !! Pay rent",
    ]
    saved = json.loads((tmp_path / "t.json").read_text(encoding="utf-8"))
    assert saved[0]["added"] == "2027-01-15"


def test_unknown_id(tmp_path, capsys):
    assert run(tmp_path, "done", "99") == 1
    assert "no task with id 99" in capsys.readouterr().err


def test_bad_priority_rejected_by_argparse(tmp_path):
    with pytest.raises(SystemExit):
        run(tmp_path, "add", "x", "-p", "urgent")


def test_empty_list_message():
    assert format_tasks([], show_all=False) == "Nothing to do. Enjoy your day!"


def test_next_id():
    assert next_id([]) == 1
    assert next_id([{"id": 4}, {"id": 2}]) == 5


def test_help_mentions_commands():
    assert "add" in build_parser().format_help()
