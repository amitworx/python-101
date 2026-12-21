"""Chapter 11.1: iterables, iterators and itertools.

Run it:
    uv run chapters/ch11-functional-tools/01-iterators/main.py
"""

import itertools
from collections.abc import Iterator


class Countdown:
    """An iterable: each for loop gets its own fresh iterator."""

    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self) -> Iterator[int]:
        return CountdownIterator(self.start)


class CountdownIterator:
    """An iterator: remembers where it is, and raises StopIteration at the end."""

    def __init__(self, current: int) -> None:
        self.current = current

    def __iter__(self) -> CountdownIterator:
        return self

    def __next__(self) -> int:
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1


def what_a_for_loop_does(items: list[str]) -> list[str]:
    seen = []
    iterator = iter(items)
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            break
        seen.append(item.upper())
    return seen


def main() -> None:
    it = iter(["a", "b"])
    print(next(it), next(it), next(it, "done"))
    print(what_a_for_loop_does(["x", "y"]))

    rocket = Countdown(3)
    print(list(rocket), list(rocket))  # works twice: an iterable, not an iterator

    print(list(itertools.islice(itertools.count(10, 5), 4)))
    print(list(itertools.chain([1, 2], (3,), "ab")))
    print(list(itertools.pairwise([100, 120, 90, 130])))
    print(list(itertools.batched(range(7), 3, strict=False)))
    print(list(itertools.accumulate([500, -200, 300])))
    sales = [("north", 10), ("north", 5), ("south", 7)]
    print(
        {
            k: sum(v for _, v in g)
            for k, g in itertools.groupby(sales, key=lambda s: s[0])
        }
    )
    print(list(itertools.product("AB", [1, 2])))
    print(len(list(itertools.combinations(range(5), 2))))


if __name__ == "__main__":
    main()
