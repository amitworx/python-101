"""Chapter 2.3: booleans, truthiness and None.

Run it:
    uv run chapters/ch02-values-and-types/03-booleans-and-none/main.py
"""


def can_vote(age: int, is_citizen: bool) -> bool:
    """Both conditions must be true."""
    return age >= 18 and is_citizen


def describe_score(score: int | None) -> str:
    """None means 'no score yet', which is different from a score of 0."""
    if score is None:
        return "not attempted"
    if score == 0:
        return "attempted, scored zero"
    return f"scored {score}"


def display_name(nickname: str) -> str:
    """An empty string is falsy, so `or` falls back to the default."""
    return nickname or "Anonymous"


def main() -> None:
    print("5 > 3:", 5 > 3, "  type:", type(5 > 3).__name__)
    print("1 < 5 < 10:", 1 < 5 < 10)  # chained comparison
    print("can_vote(20, True):", can_vote(20, True))
    print("can_vote(16, True):", can_vote(16, True))

    # Truthiness: these all count as False in an if.
    for value in [0, 0.0, "", [], {}, None, False]:
        print(f"bool({value!r:>5}) = {bool(value)}")

    print(describe_score(None), "|", describe_score(0), "|", describe_score(87))
    print(display_name(""), "|", display_name("Amit"))


if __name__ == "__main__":
    main()
