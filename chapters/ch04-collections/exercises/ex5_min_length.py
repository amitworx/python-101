"""Exercise 4.5: the word counter, counting only words of a minimum length."""

import importlib.util
from collections import Counter
from pathlib import Path

# Load the mini project's main.py by its path, so we can reuse words().
_path = Path(__file__).parents[1] / "07-project-word-counter" / "main.py"
_spec = importlib.util.spec_from_file_location("word_counter", _path)
word_counter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(word_counter)
SAMPLE, words = word_counter.SAMPLE, word_counter.words


def long_words(text: str, min_length: int = 6) -> Counter[str]:
    return Counter(w for w in words(text) if len(w) >= min_length)


if __name__ == "__main__":
    print(long_words(SAMPLE.read_text(encoding="utf-8"), 8).most_common(3))
