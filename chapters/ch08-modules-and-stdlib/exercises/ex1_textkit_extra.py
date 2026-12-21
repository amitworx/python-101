"""Exercise 8.1: a new textkit-style function, kept in its own module."""

import re


def sentence_count(text: str) -> int:
    return len([s for s in re.split(r"[.!?]+", text) if s.strip()])
