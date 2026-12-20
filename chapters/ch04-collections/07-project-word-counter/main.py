"""Chapter 4.7 mini project: a word-frequency counter.

Run it on the sample text, or on any .txt file:
    uv run chapters/ch04-collections/07-project-word-counter/main.py
    uv run chapters/ch04-collections/07-project-word-counter/main.py path/to/file.txt 5
"""

import string
import sys
from collections import Counter
from pathlib import Path

STOP_WORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "for",
        "from",
        "in",
        "is",
        "it",
        "of",
        "on",
        "one",
        "or",
        "so",
        "that",
        "the",
        "this",
        "to",
        "too",
        "we",
        "will",
        "with",
        "not",
        "do",
        "they",
        "our",
    ]
)
SAMPLE = Path(__file__).parent / "sample" / "speech.txt"


def words(text: str) -> list[str]:
    """Lower-case words with punctuation stripped from their edges."""
    return [
        w.strip(string.punctuation)
        for w in text.lower().split()
        if w.strip(string.punctuation)
    ]


def frequencies(text: str, ignore: frozenset[str] = STOP_WORDS) -> Counter[str]:
    return Counter(w for w in words(text) if w not in ignore)


def report(counts: Counter[str], top: int = 5) -> str:
    """A small bar chart drawn with characters."""
    rows = counts.most_common(top)
    if not rows:
        return "(no words)"
    width = max(len(word) for word, _ in rows)
    return "\n".join(f"{word:<{width}} {'#' * n} {n}" for word, n in rows)


def main(argv: list[str]) -> None:
    path = Path(argv[1]) if len(argv) > 1 else SAMPLE
    top = int(argv[2]) if len(argv) > 2 else 5
    text = path.read_text(encoding="utf-8")
    counts = frequencies(text)
    print(
        f"{path.name}: {len(words(text))} words, {len(counts)} distinct (ignoring common words)"
    )
    print(report(counts, top))


if __name__ == "__main__":
    main(sys.argv)
