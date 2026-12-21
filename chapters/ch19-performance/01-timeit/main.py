"""Chapter 19.1: measuring how long code takes, properly.

Run it:
    uv run chapters/ch19-performance/01-timeit/main.py
"""

import statistics
import time
import timeit
from collections.abc import Callable


def squares_loop(n: int) -> list[int]:
    result = []
    for i in range(n):
        result.append(i * i)
    return result


def squares_comprehension(n: int) -> list[int]:
    return [i * i for i in range(n)]


def squares_map(n: int) -> list[int]:
    return list(map(lambda i: i * i, range(n)))


def join_plus(words: list[str]) -> str:
    text = ""
    for w in words:
        text += w + " "
    return text


def join_method(words: list[str]) -> str:
    return " ".join(words) + " "


def best_of(func: Callable[[], object], *, repeat: int = 5, number: int = 100) -> float:
    """Seconds per call: the fastest of `repeat` rounds of `number` calls each.

    The minimum is the best estimate of the code's own speed; slower rounds were
    disturbed by other programs, the garbage collector and so on.
    """
    times = timeit.repeat(func, repeat=repeat, number=number)
    return min(times) / number


def report(name: str, seconds: float) -> str:
    if seconds >= 1e-3:
        return f"{name:<24}{seconds * 1e3:8.2f} ms"
    if seconds >= 1e-6:
        return f"{name:<24}{seconds * 1e6:8.1f} µs"
    return f"{name:<24}{seconds * 1e9:8.1f} ns"


def wall_clock_demo() -> None:
    """For one slow operation, perf_counter is enough. Never use time.time() for timing."""
    start = time.perf_counter()
    sum(i * i for i in range(2_000_000))
    elapsed = time.perf_counter() - start
    print(f"one run of a 2-million-step sum: {elapsed:.3f} s")


def spread_demo() -> None:
    """Timings vary from run to run: always repeat, and look at the spread."""
    times = [
        t / 200 * 1e6
        for t in timeit.repeat(
            lambda: squares_comprehension(1_000), repeat=7, number=200
        )
    ]
    print(
        f"7 rounds (µs per call): min {min(times):.1f}, median {statistics.median(times):.1f}, max {max(times):.1f}"
    )


def main() -> None:
    n = 10_000
    for name, func in [
        ("for loop + append", squares_loop),
        ("list comprehension", squares_comprehension),
        ("map + lambda", squares_map),
    ]:
        print(report(name, best_of(lambda f=func: f(n))))  # type: ignore[misc]

    words = ["namaste"] * 10_000
    print(report("str += in a loop", best_of(lambda: join_plus(words))))
    print(report('" ".join()', best_of(lambda: join_method(words))))

    haystack_list = list(range(10_000))
    haystack_set = set(haystack_list)
    print(
        report("9_999 in list", best_of(lambda: 9_999 in haystack_list, number=1_000))
    )
    print(report("9_999 in set", best_of(lambda: 9_999 in haystack_set, number=1_000)))

    wall_clock_demo()
    spread_demo()


if __name__ == "__main__":
    main()
