"""Exercise 19.5: the most common words in a large file, using little memory."""

import heapq
import re
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

WORD = re.compile(r"[a-z']+")


def words(lines: Iterable[str]) -> Iterator[str]:
    """A generator: one line in memory at a time, however big the file."""
    for line in lines:
        yield from WORD.findall(line.lower())


def top_words(path: Path, k: int = 3) -> list[tuple[str, int]]:
    with path.open(encoding="utf-8") as f:
        counts = Counter(words(f))
    return counts.most_common(k)


def top_words_heap(counts: dict[str, int], k: int) -> list[tuple[str, int]]:
    """Same answer as Counter.most_common for ties broken by first appearance."""
    return heapq.nlargest(k, counts.items(), key=lambda kv: kv[1])
