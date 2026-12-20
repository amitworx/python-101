"""Chapter 3.5 mini project: a number-guessing game.

The computer picks a secret number; you guess, and it says higher or lower.
You have a limited number of tries.

Run it:
    uv run chapters/ch03-control-flow/05-project-guessing-game/main.py
"""

import random
from collections.abc import Callable

LOW, HIGH = 1, 100
MAX_TRIES = 7


def check_guess(guess: int, secret: int) -> str:
    if guess < secret:
        return "higher"
    if guess > secret:
        return "lower"
    return "correct"


def parse_guess(text: str) -> int | None:
    """A whole number in range, or None if the text isn't one."""
    text = text.strip()
    if not text.lstrip("-").isdigit():
        return None
    number = int(text)
    return number if LOW <= number <= HIGH else None


def play(
    secret: int,
    ask: Callable[[str], str] = input,
    say: Callable[[str], None] = print,
    max_tries: int = MAX_TRIES,
) -> int | None:
    """Run one game. Returns the number of tries used, or None if the player lost."""
    say(f"I'm thinking of a number from {LOW} to {HIGH}. You have {max_tries} tries.")
    tries = 0
    while tries < max_tries:
        guess = parse_guess(ask(f"Try {tries + 1}: "))
        if guess is None:
            say(f"Please type a whole number from {LOW} to {HIGH}.")
            continue  # a bad entry doesn't use up a try
        tries += 1
        match check_guess(guess, secret):
            case "correct":
                word = "try" if tries == 1 else "tries"
                say(f"Correct! You got it in {tries} {word}.")
                return tries
            case hint:
                say(f"Go {hint}.")
    say(f"Out of tries. The number was {secret}.")
    return None


def main() -> None:
    play(random.randint(LOW, HIGH))


if __name__ == "__main__":
    main()
