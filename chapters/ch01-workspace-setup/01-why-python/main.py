"""Chapter 1.1: a taste of why people like Python.

This short program reads a sentence, counts the words, and prints the most
common ones. The same job in C or Java takes several times more code.

Run it:
    uv run chapters/ch01-workspace-setup/01-why-python/main.py
"""

from collections import Counter

TEXT = """Python is easy to read. Python is easy to write.
Python runs data science, web apps, automation and AI."""


def top_words(text: str, how_many: int = 3) -> list[tuple[str, int]]:
    """Return the most common words in text, ignoring case and full stops."""
    words = text.lower().replace(".", " ").replace(",", " ").split()
    return Counter(words).most_common(how_many)


def main() -> None:
    for word, count in top_words(TEXT):
        print(f"{word:>8}: {count}")


if __name__ == "__main__":
    main()
