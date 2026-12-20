import pytest
from main import clean_name, greeting, part_of_day


@pytest.mark.parametrize(
    ("hour", "expected"),
    [
        (5, "morning"),
        (11, "morning"),
        (12, "afternoon"),
        (17, "evening"),
        (21, "night"),
        (0, "night"),
        (4, "night"),
    ],
)
def test_part_of_day(hour, expected):
    assert part_of_day(hour) == expected


def test_bad_hour_is_rejected():
    with pytest.raises(ValueError):
        part_of_day(24)


def test_clean_name_tidies_spacing_and_case():
    assert clean_name("  amit   sharma ") == "Amit Sharma"


def test_empty_name_becomes_friend():
    assert clean_name("   ") == "friend"


def test_full_greeting():
    assert greeting("amit", 9) == "Good morning, Amit! Welcome to Python."
