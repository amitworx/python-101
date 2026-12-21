"""Chapter 19.4: caching, and picking the right data structure.

Run it:
    uv run chapters/ch19-performance/04-caching-and-data-structures/main.py
"""

import heapq
import sys
import timeit
import tracemalloc
from collections import deque
from dataclasses import dataclass
from functools import cache, lru_cache

# ---- Caching ----

calls = 0


def grid_paths_plain(rows: int, cols: int) -> int:
    """Ways to walk from the top-left to the bottom-right corner, moving only right or down."""
    global calls
    calls += 1
    if rows == 1 or cols == 1:
        return 1
    return grid_paths_plain(rows - 1, cols) + grid_paths_plain(rows, cols - 1)


@cache
def grid_paths(rows: int, cols: int) -> int:
    if rows == 1 or cols == 1:
        return 1
    return grid_paths(rows - 1, cols) + grid_paths(rows, cols - 1)


@lru_cache(maxsize=256)
def shipping_quote(pincode: str, weight_kg: int) -> int:
    """Pretend this calls a slow courier API. lru_cache keeps only the 256 most recent answers."""
    zone = int(pincode[0])
    return 40 + zone * 5 + weight_kg * 12


def caching_demo() -> None:
    global calls
    calls = 0
    print("plain:", grid_paths_plain(12, 12), f"({calls:,} calls)")
    print("cached:", grid_paths(12, 12), grid_paths.cache_info())
    print("big grid, cached:", grid_paths(60, 60))
    for pin in ["302001", "302001", "400001", "302001"]:
        shipping_quote(pin, 2)
    print(shipping_quote.cache_info())


# ---- Data structures ----


def queue_demo(n: int = 20_000) -> None:
    def with_list() -> None:
        q = list(range(n))
        while q:
            q.pop(0)  # every pop shifts all the remaining items left: O(n)

    def with_deque() -> None:
        q = deque(range(n))
        while q:
            q.popleft()  # O(1)

    t_list = min(timeit.repeat(with_list, repeat=3, number=1))
    t_deque = min(timeit.repeat(with_deque, repeat=3, number=1))
    print(
        f"empty a {n:,}-item queue from the front: list {t_list * 1000:.1f} ms, deque {t_deque * 1000:.2f} ms"
    )


def top_k(scores: dict[str, int], k: int) -> list[tuple[str, int]]:
    """The k highest scores without sorting everything: O(n log k)."""
    return heapq.nlargest(k, scores.items(), key=lambda item: item[1])


def merge_by_time(*streams: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Merge already-sorted event streams lazily, like merging log files."""
    return list(heapq.merge(*streams))


# ---- Memory ----


@dataclass
class PointDict:
    x: float
    y: float


@dataclass(slots=True)
class PointSlots:
    x: float
    y: float


def memory_of(make: type, n: int = 100_000) -> int:
    """Bytes allocated to create n objects, measured with tracemalloc."""
    tracemalloc.start()
    objects = [make(float(i), float(i)) for i in range(n)]
    current, _peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del objects
    return current


def memory_demo() -> None:
    print(
        f"100,000 points: dataclass {memory_of(PointDict) / 1e6:.1f} MB, slots=True {memory_of(PointSlots) / 1e6:.1f} MB"
    )
    numbers = list(range(1_000_000))
    print(
        f"a list of a million ints: {sys.getsizeof(numbers) / 1e6:.1f} MB for the list alone (plus the int objects)"
    )
    squares = (n * n for n in range(1_000_000))
    print(f"a generator over a million squares: {sys.getsizeof(squares)} bytes")


def main() -> None:
    caching_demo()
    queue_demo()
    scores = {"Asha": 91, "Ravi": 78, "Meera": 88, "Kabir": 95, "Zoya": 84}
    print("top 3:", top_k(scores, 3))
    print("merged:", merge_by_time([(1, "a"), (4, "d")], [(2, "b"), (3, "c")]))
    memory_demo()


if __name__ == "__main__":
    main()
