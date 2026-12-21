"""Exercise 16.1: count words in many files at once with a thread pool."""

import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORD = re.compile(r"[a-z']+")


def count_file(path: Path) -> Counter[str]:
    return Counter(WORD.findall(path.read_text(encoding="utf-8").lower()))


def count_all(paths: list[Path], workers: int = 8) -> Counter[str]:
    total: Counter[str] = Counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for counts in pool.map(count_file, paths):
            total += counts  # merge in the main thread: no shared state, no lock needed
    return total


if __name__ == "__main__":
    here = Path(__file__).parents[1]
    files = sorted(here.rglob("*.py"))
    print(len(files), "files;", count_all(files).most_common(5))
