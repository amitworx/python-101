import pytest
from main import check_guess, parse_guess, play


def make_player(*answers):
    """A fake player: returns the given answers in order, like typing them."""
    remaining = iter(answers)
    return lambda _prompt: next(remaining)


def test_check_guess():
    assert check_guess(10, 50) == "higher"
    assert check_guess(90, 50) == "lower"
    assert check_guess(50, 50) == "correct"


@pytest.mark.parametrize(
    ("text", "expected"), [("42", 42), (" 7 ", 7), ("1", 1), ("100", 100)]
)
def test_parse_guess_accepts(text, expected):
    assert parse_guess(text) == expected


@pytest.mark.parametrize("text", ["", "abc", "0", "101", "-5", "4.5"])
def test_parse_guess_rejects(text):
    assert parse_guess(text) is None


def test_win_on_third_try():
    messages = []
    tries = play(37, ask=make_player("50", "25", "37"), say=messages.append)
    assert tries == 3
    assert messages[1:] == [
        "Go lower.",
        "Go higher.",
        "Correct! You got it in 3 tries.",
    ]


def test_bad_input_does_not_use_a_try():
    messages = []
    assert play(5, ask=make_player("five", "5"), say=messages.append) == 1
    assert "Correct! You got it in 1 try." in messages


def test_lose_after_max_tries():
    messages = []
    result = play(99, ask=make_player("1", "2", "3"), say=messages.append, max_tries=3)
    assert result is None
    assert messages[-1] == "Out of tries. The number was 99."


class HalvingPlayer:
    """Always guesses the middle of the range that is still possible."""

    def __init__(self) -> None:
        self.low, self.high, self.guess = 1, 100, 0

    def ask(self, _prompt: str) -> str:
        self.guess = (self.low + self.high) // 2
        return str(self.guess)

    def listen(self, message: str) -> None:
        if message == "Go higher.":
            self.low = self.guess + 1
        elif message == "Go lower.":
            self.high = self.guess - 1


def test_halving_always_wins_within_seven_tries():
    """Halving the range each time finds any number 1-100 in at most 7 guesses."""
    for secret in range(1, 101):
        player = HalvingPlayer()
        assert play(secret, ask=player.ask, say=player.listen) is not None
