"""Exercise 5.3: highest marks first; equal marks in alphabetical order."""


def rank(students: list[tuple[str, int]]) -> list[str]:
    ordered = sorted(students, key=lambda s: (-s[1], s[0]))
    return [f"{i}. {name} ({marks})" for i, (name, marks) in enumerate(ordered, 1)]


if __name__ == "__main__":
    print("\n".join(rank([("Ravi", 78), ("Asha", 91), ("Kabir", 78), ("Meera", 85)])))
