from main import append_line, count_lines_matching, describe, write_journal


def test_write_and_read(tmp_path):
    path = write_journal(tmp_path, ["one", "two"])
    assert path == tmp_path / "journal" / "today.txt"
    assert path.read_text(encoding="utf-8") == "one\ntwo\n"


def test_append_and_count(tmp_path):
    path = write_journal(tmp_path, ["Learned A"])
    append_line(path, "learned B")
    append_line(path, "something else")
    assert count_lines_matching(path, "LEARNED") == 2


def test_describe(tmp_path):
    info = describe(tmp_path / "data" / "sales.csv")
    assert info == {
        "name": "sales.csv",
        "stem": "sales",
        "suffix": ".csv",
        "parent": "data",
        "exists": "False",
    }
