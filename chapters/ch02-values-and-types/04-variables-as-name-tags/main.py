"""Chapter 2.4: variables are name tags attached to values, not boxes.

Run it:
    uv run chapters/ch02-values-and-types/04-variables-as-name-tags/main.py
"""

MAX_STUDENTS = 40  # UPPER_CASE signals "please don't change this"


def add_student(roster: list[str], name: str) -> list[str]:
    """Return a NEW list with the student added; the original is untouched."""
    return [*roster, name]


def main() -> None:
    # Rebinding: the tag moves to a new value.
    score = 10
    score = score + 5
    print("score:", score)

    # Two tags on one list: changing it through one name shows through the other.
    class_a = ["Asha", "Ravi"]
    also_class_a = class_a
    also_class_a.append("Meera")
    print("class_a:", class_a)
    print("same object?", class_a is also_class_a)

    # A copy is a separate list.
    backup = class_a.copy()
    backup.append("Zoya")
    print("class_a:", class_a, " backup:", backup)

    # Multiple assignment and swapping.
    x, y = 1, 2
    x, y = y, x
    print("x, y =", x, y)

    print("new roster:", add_student(class_a, "Kabir"), " original:", class_a)
    print(
        "type(score):", type(score).__name__, " type(class_a):", type(class_a).__name__
    )


if __name__ == "__main__":
    main()
