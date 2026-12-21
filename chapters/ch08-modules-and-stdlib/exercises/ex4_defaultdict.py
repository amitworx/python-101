"""Exercise 8.4: index which lines each word appears on, using defaultdict(set)."""

from collections import defaultdict


def word_index(lines: list[str]) -> dict[str, list[int]]:
    index: defaultdict[str, set[int]] = defaultdict(set)
    for number, line in enumerate(lines, start=1):
        for word in line.lower().split():
            index[word.strip(".,!?")].add(number)
    return {word: sorted(numbers) for word, numbers in sorted(index.items())}
