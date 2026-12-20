"""Chapter 3.3: while loops, break, continue and the loop else.

Run it:
    uv run chapters/ch03-control-flow/03-while-loops/main.py
"""

from collections.abc import Callable


def years_to_double(principal: float, rate_percent: float) -> int:
    """Repeat until a condition is met: we don't know the count in advance."""
    if rate_percent <= 0:
        raise ValueError("rate must be positive or the money never doubles")
    years = 0
    amount = principal
    while amount < 2 * principal:
        amount *= 1 + rate_percent / 100
        years += 1
    return years


def ask_until_valid(ask: Callable[[str], str] = input) -> int:
    """Keep asking until the answer is a whole number from 1 to 10.

    `ask` is input() by default; tests pass in a fake that returns ready answers.
    """
    while True:
        answer = ask("Pick a number from 1 to 10: ").strip()
        if not answer.isdigit():
            print("Please type digits only.")
            continue  # skip the rest, ask again
        number = int(answer)
        if 1 <= number <= 10:
            return number  # return also ends the loop
        print("Out of range.")


def first_negative(values: list[float]) -> float | None:
    """for ... else: the else runs only if the loop finished without break."""
    for value in values:
        if value < 0:
            found = value
            break
    else:
        return None
    return found


def collatz_steps(n: int) -> int:
    """Count steps to reach 1: halve even numbers, 3n + 1 for odd ones."""
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def main() -> None:
    print("Years to double at 8%:", years_to_double(10_000, 8))
    print("First negative:", first_negative([4, 7, -2, 9]))
    print("First negative in [1, 2]:", first_negative([1, 2]))
    print("Collatz steps from 27:", collatz_steps(27))
    print("You picked", ask_until_valid())


if __name__ == "__main__":
    main()
