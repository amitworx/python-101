import pytest
from ex1_fizzbuzz import fizzbuzz
from ex2_digit_sum import digit_sum
from ex3_grade_match import grade
from ex4_password_strength import strength
from ex5_difficulty import settings


def test_fizzbuzz():
    assert [fizzbuzz(i) for i in range(1, 16)] == [
        "1",
        "2",
        "Fizz",
        "4",
        "Buzz",
        "Fizz",
        "7",
        "8",
        "Fizz",
        "Buzz",
        "11",
        "Fizz",
        "13",
        "14",
        "FizzBuzz",
    ]


def test_digit_sum():
    assert digit_sum(2027) == 11
    assert digit_sum(0) == 0
    assert digit_sum(-45) == 9


@pytest.mark.parametrize(
    ("marks", "expected"), [(90, "A"), (75, "B"), (60, "C"), (40, "D"), (0, "F")]
)
def test_grade_match(marks, expected):
    assert grade(marks) == expected


def test_grade_match_rejects_bad_marks():
    with pytest.raises(ValueError):
        grade(150)


def test_strength():
    assert strength("abc") == "weak"
    assert strength("password1") == "medium"
    assert strength("Tr0ub4dor&3xyz") == "strong"


def test_settings():
    assert settings("Easy") == (10, 5)
    assert settings("") == (100, 7)
    assert settings("h") == (1000, 10)
    with pytest.raises(ValueError):
        settings("impossible")
