import json

from ex1_clean_names import clean_names_file
from ex2_wc import wc
from ex3_csv_to_json import csv_to_json
from ex4_hashtags import tags
from ex5_month_filter import expense_report, rows_for_month


def test_clean_names(tmp_path):
    src = tmp_path / "in.txt"
    src.write_text("  asha  rao\nRAVI\n\nAsha Rao\nmeera\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    assert clean_names_file(src, out) == 3
    assert out.read_text(encoding="utf-8") == "Asha Rao\nMeera\nRavi\n"


def test_wc(tmp_path):
    p = tmp_path / "t.txt"
    p.write_text("one two\nthree\n", encoding="utf-8")
    assert wc(p) == (2, 3, 14)


def test_csv_to_json(tmp_path):
    src = tmp_path / "a.csv"
    src.write_text("name,city\nAsha,Jaipur\n", encoding="utf-8")
    out = tmp_path / "a.json"
    assert csv_to_json(src, out) == 1
    assert json.loads(out.read_text(encoding="utf-8")) == [
        {"name": "Asha", "city": "Jaipur"}
    ]


def test_tags():
    post = "Loving #Python and #AI with @amit! email me@x.com #100DaysOfCode"
    assert tags(post) == {
        "hashtags": ["python", "ai", "100daysofcode"],
        "mentions": ["amit"],
    }


def test_month_filter():
    rows, _ = expense_report.load_expenses(expense_report.SAMPLE)
    assert len(rows_for_month(rows, "2027-01")) == 9
    assert rows_for_month(rows, "2027-02") == []
