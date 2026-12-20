import pytest
from main import ask_until_valid, collatz_steps, first_negative, years_to_double


def test_years_to_double():
    assert years_to_double(10_000, 8) == 10
    assert years_to_double(1, 100) == 1


def test_zero_rate_is_rejected_instead_of_looping_forever():
    with pytest.raises(ValueError):
        years_to_double(100, 0)


def test_ask_until_valid_skips_bad_answers(capsys):
    answers = iter(["abc", "42", " 7 "])
    assert ask_until_valid(lambda _prompt: next(answers)) == 7
    printed = capsys.readouterr().out
    assert "digits only" in printed
    assert "Out of range" in printed


def test_first_negative():
    assert first_negative([4, -2, -9]) == -2
    assert first_negative([1, 2]) is None
    assert first_negative([]) is None


def test_collatz():
    assert collatz_steps(1) == 0
    assert collatz_steps(6) == 8
    assert collatz_steps(27) == 111
