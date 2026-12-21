import json
from decimal import Decimal as D

from main import SAMPLE, load_expenses, text_report, totals_by_category, write_outputs


def test_load_skips_bad_amounts():
    rows, errors = load_expenses(SAMPLE)
    assert len(rows) == 9
    assert errors == ["line 11: bad amount 'abc'"]
    assert rows[-1]["description"] == "(no description)"


def test_totals_sorted_biggest_first():
    rows, _ = load_expenses(SAMPLE)
    totals = totals_by_category(rows)
    assert list(totals) == ["Food", "Bills", "Transport", "Health"]
    assert totals["Food"] == D("6260.75")
    assert sum(totals.values()) == D("10154.75")


def test_report_mentions_skipped_rows():
    report = text_report(
        {"Food": D("75"), "Bills": D("25")}, ["line 3: bad amount 'x'"]
    )
    assert "Food               75.00    75.0%  ###############" in report
    assert report.endswith("  line 3: bad amount 'x'")


def test_write_outputs(tmp_path):
    txt, js = write_outputs(tmp_path / "out", {"Food": D("10.50")}, "hello")
    assert txt.read_text(encoding="utf-8") == "hello\n"
    assert json.loads(js.read_text(encoding="utf-8")) == {"Food": "10.50"}
