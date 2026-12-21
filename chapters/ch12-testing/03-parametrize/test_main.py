import pytest
from main import is_strong, password_problems


@pytest.mark.parametrize(
    "password",
    ["Jaipur#Pink2026", "C0rrect-Horse!", "x" * 3 + "Y9!" + "z" * 5],
)
def test_strong_passwords(password):
    assert is_strong(password)


@pytest.mark.parametrize(
    ("password", "missing"),
    [
        ("Sh0rt!", "at least 10 characters"),
        ("alllower123!", "an upper-case letter"),
        ("ALLUPPER123!", "a lower-case letter"),
        ("NoDigitsHere!", "a digit"),
        ("NoSymbols123", "a symbol"),
        ("Password123!", "not a common password"),
    ],
    ids=["short", "no-upper", "no-lower", "no-digit", "no-symbol", "common"],
)
def test_each_rule(password, missing):
    assert missing in password_problems(password)


@pytest.mark.parametrize("password", ["", " " * 12])
def test_empty_ish_passwords_fail_many_rules(password):
    assert len(password_problems(password)) >= 4


@pytest.mark.parametrize(
    "password",
    [
        "Qwerty12345!",
        pytest.param(
            "P@ssw0rd2026!",
            marks=pytest.mark.xfail(reason="leetspeak not detected yet"),
        ),
    ],
)
def test_common_passwords_with_decoration(password):
    assert "not a common password" in password_problems(password)
