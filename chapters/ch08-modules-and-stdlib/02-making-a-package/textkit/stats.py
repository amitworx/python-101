"""Functions that measure text."""

from .cleaning import clean  # relative import: from this same package

WORDS_PER_MINUTE = 200


def word_count(text: str) -> int:
    return len(clean(text).split()) if text.strip() else 0


def reading_time_minutes(text: str, wpm: int = WORDS_PER_MINUTE) -> int:
    """Rounded up, with a minimum of 1 minute for any non-empty text."""
    words = word_count(text)
    return 0 if words == 0 else max(1, -(-words // wpm))
