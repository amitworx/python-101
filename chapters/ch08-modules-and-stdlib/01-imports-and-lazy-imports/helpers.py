"""A tiny module imported by main.py. Its top-level code runs once, on first import."""

print("(helpers.py is being imported)")

GREETING = "Namaste"


def shout(text: str) -> str:
    return text.upper() + "!"


if __name__ == "__main__":
    print("helpers.py was run directly, not imported")
