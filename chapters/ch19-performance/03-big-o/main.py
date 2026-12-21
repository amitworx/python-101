"""Chapter 19.3: Big-O, by counting steps and by timing.

Run it:
    uv run chapters/ch19-performance/03-big-o/main.py
"""

import bisect
import random
import timeit
from collections.abc import Callable, Sequence
from functools import partial


class Counter:
    """Counts comparisons, so growth can be measured exactly instead of timed."""

    def __init__(self) -> None:
        self.steps = 0


def linear_search(items: Sequence[int], target: int, c: Counter) -> int:  # O(n)
    for i, item in enumerate(items):
        c.steps += 1
        if item == target:
            return i
    return -1


def binary_search(
    items: Sequence[int], target: int, c: Counter
) -> int:  # O(log n), items sorted
    lo, hi = 0, len(items)
    while lo < hi:
        c.steps += 1
        mid = (lo + hi) // 2
        if items[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(items) and items[lo] == target else -1


def has_duplicates_pairs(items: Sequence[int], c: Counter) -> bool:  # O(n²)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            c.steps += 1
            if items[i] == items[j]:
                return True
    return False


def has_duplicates_set(items: Sequence[int], c: Counter) -> bool:  # O(n)
    seen: set[int] = set()
    for item in items:
        c.steps += 1
        if item in seen:
            return True
        seen.add(item)
    return False


def steps(func: Callable[..., object], *args: object) -> int:
    c = Counter()
    func(*args, c)
    return c.steps


def growth_table(sizes: Sequence[int]) -> list[tuple[int, int, int, int, int]]:
    """Worst-case steps for each algorithm at each size (all items distinct, target absent)."""
    rows = []
    for n in sizes:
        items = list(range(n))
        rows.append(
            (
                n,
                steps(linear_search, items, -1),
                steps(binary_search, items, -1),
                steps(has_duplicates_pairs, items),
                steps(has_duplicates_set, items),
            )
        )
    return rows


def timed_doubling() -> None:
    """Timing tells the same story: double n and see what happens to the time."""
    previous = None
    for n in (1_000, 2_000, 4_000):
        items = random.Random(1).sample(range(10 * n), n)
        seconds = min(
            timeit.repeat(
                partial(has_duplicates_pairs, items, Counter()), repeat=3, number=1
            )
        )
        ratio = f"  x{seconds / previous:.1f}" if previous else ""
        print(f"pairs, n={n:>5}: {seconds * 1000:7.1f} ms{ratio}")
        previous = seconds


def main() -> None:
    print(f"{'n':>7} {'linear':>8} {'binary':>7} {'pairs':>12} {'set':>8}")
    for n, lin, bins, pairs, st in growth_table([10, 100, 1_000, 10_000]):
        print(f"{n:>7,} {lin:>8,} {bins:>7,} {pairs:>12,} {st:>8,}")
    timed_doubling()

    scores = sorted([72, 45, 91, 60, 88, 30, 79])
    print("insert 75 keeping order:", end=" ")
    bisect.insort(scores, 75)
    print(scores, "| rank of 80:", bisect.bisect_left(scores, 80))


if __name__ == "__main__":
    main()
