import pytest
from main import grade, is_leap_year, shipping_cost, ticket_label


@pytest.mark.parametrize(
    ("marks", "expected"),
    [
        (100, "A"),
        (90, "A"),
        (89, "B"),
        (75, "B"),
        (74, "C"),
        (60, "C"),
        (59, "D"),
        (40, "D"),
        (39, "F"),
        (0, "F"),
    ],
)
def test_grade_boundaries(marks, expected):
    assert grade(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101])
def test_grade_rejects_impossible_marks(bad):
    with pytest.raises(ValueError):
        grade(bad)


def test_shipping():
    assert shipping_cost(300, is_member=False) == 49.0
    assert shipping_cost(499, is_member=False) == 0.0
    assert shipping_cost(10, is_member=True) == 0.0


@pytest.mark.parametrize(
    ("year", "leap"), [(1900, False), (2000, True), (2024, True), (2027, False)]
)
def test_leap_years(year, leap):
    assert is_leap_year(year) is leap


def test_ticket_label():
    assert ticket_label(11) == "child"
    assert ticket_label(12) == "adult"
