"""Chapter 11.2: generators — lazy sequences with yield.

Run it:
    uv run chapters/ch11-functional-tools/02-generators/main.py
"""

import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

HERE = Path(__file__).parent


def countdown(start: int) -> Iterator[int]:
    while start > 0:
        yield start  # pause here and hand a value to the caller
        start -= 1


def read_lines(path: Path) -> Iterator[str]:
    """Yield one stripped line at a time: works on files bigger than memory."""
    with path.open(encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")


def parse_log(lines: Iterable[str]) -> Iterator[dict[str, str]]:
    for line in lines:
        if not line or line.startswith("#"):
            continue
        time, level, message = line.split(" ", 2)
        yield {"time": time, "level": level, "message": message}


def only(level: str, records: Iterable[dict[str, str]]) -> Iterator[dict[str, str]]:
    return (r for r in records if r["level"] == level)  # a generator expression


def chunks(text: str, size: int) -> Iterator[str]:
    """Split text into chunks — the first step of RAG in Chapter 23."""
    for start in range(0, len(text), size):
        yield text[start : start + size]


def flatten(nested: Iterable) -> Iterator:
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)  # delegate to another generator
        else:
            yield item


def main() -> None:
    gen = countdown(3)
    print(gen)
    print(next(gen), list(gen))

    squares_list = [n * n for n in range(1_000_000)]
    squares_gen = (n * n for n in range(1_000_000))
    print(
        f"list: {sys.getsizeof(squares_list):,} bytes, generator: {sys.getsizeof(squares_gen)} bytes"
    )
    print(sum(squares_gen))

    pipeline = only("ERROR", parse_log(read_lines(HERE / "app.log")))
    for record in pipeline:
        print(record["time"], record["message"])

    print(list(chunks("Python makes AI work easier.", 10)))
    print(list(flatten([1, [2, [3, 4]], 5])))


if __name__ == "__main__":
    main()
