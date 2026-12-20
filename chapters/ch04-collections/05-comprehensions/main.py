"""Chapter 4.5: comprehensions — build collections in one readable line.

Run it:
    uv run chapters/ch04-collections/05-comprehensions/main.py
"""


def squares(n: int) -> list[int]:
    return [x * x for x in range(1, n + 1)]


def passed(marks: dict[str, int], pass_mark: int = 40) -> list[str]:
    """Filter with if: only names whose mark is at least the pass mark."""
    return [name for name, mark in marks.items() if mark >= pass_mark]


def labels(marks: dict[str, int]) -> dict[str, str]:
    """A dict comprehension with a conditional expression for the value."""
    return {name: ("pass" if mark >= 40 else "fail") for name, mark in marks.items()}


def word_lengths(text: str) -> set[int]:
    return {len(word) for word in text.split()}


def flatten(rows: list[list[int]]) -> list[int]:
    """Two for clauses: read them left to right, like nested loops."""
    return [cell for row in rows for cell in row]


def main() -> None:
    marks = {"Asha": 91, "Ravi": 35, "Meera": 67}
    print(squares(5))
    print(passed(marks))
    print(labels(marks))
    print(sorted(word_lengths("the quick brown fox jumps")))
    print(flatten([[1, 2], [3], [4, 5, 6]]))
    total = sum(x * x for x in range(1, 1_000_001))  # generator: no big list made
    print(f"sum of the first million squares: {total:,}")


if __name__ == "__main__":
    main()
