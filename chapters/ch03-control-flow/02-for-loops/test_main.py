import pytest
from main import multiplication_table, ranked, report_card, total_and_count_above


def test_multiplication_table():
    lines = multiplication_table(7, 3)
    assert lines == ["7 x  1 =   7", "7 x  2 =  14", "7 x  3 =  21"]


def test_accumulator():
    assert total_and_count_above([12.5, 0.0, 33.1, 8.4, 41.0], 30) == (95.0, 2)
    assert total_and_count_above([], 30) == (0.0, 0)


def test_ranked_starts_at_one():
    assert ranked(["A", "B"]) == ["1. A", "2. B"]


def test_report_card():
    assert report_card(["Maths"], [91]) == ["Maths       91"]


def test_zip_strict_catches_missing_marks():
    with pytest.raises(ValueError):
        report_card(["Maths", "Science"], [91])
