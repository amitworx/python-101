"""Chapter 4.6: choosing the right collection, and why it matters for speed.

Run it:
    uv run chapters/ch04-collections/06-choosing-a-collection/main.py
"""

from timeit import timeit


def membership_timings(size: int = 100_000, repeats: int = 200) -> tuple[float, float]:
    """Time looking up the last item in a list versus a set of the same items."""
    as_list = list(range(size))
    as_set = set(as_list)
    target = size - 1
    list_time = timeit(lambda: target in as_list, number=repeats)
    set_time = timeit(lambda: target in as_set, number=repeats)
    return list_time, set_time


def main() -> None:
    list_time, set_time = membership_timings()
    print(f"list lookup: {list_time * 1000:8.2f} ms")
    print(f"set lookup : {set_time * 1000:8.2f} ms")
    print(f"the set was about {list_time / set_time:,.0f} times faster")


if __name__ == "__main__":
    main()
