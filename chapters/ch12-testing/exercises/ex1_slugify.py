"""Exercise 12.1: the function under test. The tests are the exercise (see test_exercises.py)."""

import re
import unicodedata


def slugify(title: str, max_length: int = 60) -> str:
    """'Python 101: Café Edition!' -> 'python-101-cafe-edition'."""
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(text) > max_length:
        text = text[:max_length].rsplit("-", 1)[0]
    return text
