"""Exercise 6.2: count lines, words and characters in a file, like the Unix wc tool."""

import sys
from pathlib import Path


def wc(path: Path) -> tuple[int, int, int]:
    lines = words = chars = 0
    with path.open(encoding="utf-8") as file:
        for line in file:
            lines += 1
            words += len(line.split())
            chars += len(line)
    return lines, words, chars


if __name__ == "__main__":
    for name in sys.argv[1:] or [__file__]:
        print(*wc(Path(name)), name)
