"""Chapter 1.5 mini project: a greeting script that reads your name.

Run it:
    uv run chapters/ch01-workspace-setup/05-project-greeting-script/main.py
"""

from datetime import datetime


def part_of_day(hour: int) -> str:
    """Turn an hour from 0 to 23 into morning, afternoon, evening or night."""
    if not 0 <= hour <= 23:
        raise ValueError(f"hour must be between 0 and 23, got {hour}")
    if 5 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 21:
        return "evening"
    return "night"


def clean_name(raw: str) -> str:
    """Trim spaces and capitalise each word. An empty answer becomes 'friend'."""
    name = " ".join(raw.split())
    return name.title() if name else "friend"


def greeting(raw_name: str, hour: int) -> str:
    """Build the full greeting message."""
    return f"Good {part_of_day(hour)}, {clean_name(raw_name)}! Welcome to Python."


def main() -> None:
    raw_name = input("What is your name? ")
    print(greeting(raw_name, datetime.now().hour))


if __name__ == "__main__":
    main()
