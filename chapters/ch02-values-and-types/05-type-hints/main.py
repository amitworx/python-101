"""Chapter 2.5: type hints.

Hints describe what a function expects and returns. Python ignores them when
running; tools such as mypy, pyright and your editor read them to catch bugs.

Run it:
    uv run chapters/ch02-values-and-types/05-type-hints/main.py
Check it:
    uv run mypy chapters/ch02-values-and-types/05-type-hints/main.py
"""

type Marks = dict[str, float]  # a type alias, written with the `type` statement


def percentage(obtained: float, maximum: float) -> float:
    return obtained / maximum * 100


def top_student(marks: Marks) -> str | None:
    """Name with the highest mark, or None when there are no marks."""
    if not marks:
        return None
    return max(marks, key=marks.__getitem__)


def greet(name: str, times: int = 1) -> str:
    return " ".join([f"Hello, {name}!"] * times)


def main() -> None:
    marks: Marks = {"Asha": 91.5, "Ravi": 78, "Meera": 88}
    print(f"{percentage(45, 60):.1f}%")
    print("Top:", top_student(marks))
    print("Top of nobody:", top_student({}))
    print(greet("Amit", times=2))


if __name__ == "__main__":
    main()
