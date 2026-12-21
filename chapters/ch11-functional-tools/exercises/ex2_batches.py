"""Exercise 11.2: read a large file in batches of lines, lazily."""

from collections.abc import Iterator
from itertools import batched
from pathlib import Path


def read_in_batches(path: Path, size: int) -> Iterator[list[str]]:
    with path.open(encoding="utf-8") as file:
        lines = (line.rstrip("\n") for line in file if line.strip())
        for batch in batched(lines, size, strict=False):
            yield list(batch)


if __name__ == "__main__":
    log = Path(__file__).parents[1] / "02-generators" / "app.log"
    for number, batch in enumerate(read_in_batches(log, 3), start=1):
        print(number, batch)
