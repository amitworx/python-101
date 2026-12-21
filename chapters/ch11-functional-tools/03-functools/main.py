"""Chapter 11.3: functools — caching, partial functions, reduce and more.

Run it:
    uv run chapters/ch11-functional-tools/03-functools/main.py
"""

import operator
import time
from functools import cache, lru_cache, partial, reduce, singledispatch, wraps

CALLS = {"slow_square": 0}


@cache
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)


@lru_cache(maxsize=128)
def slow_square(n: int) -> int:
    CALLS["slow_square"] += 1
    time.sleep(0.05)  # pretend this is an expensive API call
    return n * n


def power(base: float, exponent: float) -> float:
    return base**exponent


square = partial(power, exponent=2)
cube = partial(power, exponent=3)
print_error = partial(print, "ERROR:", sep=" ")


def product(numbers: list[int]) -> int:
    return reduce(operator.mul, numbers, 1)


@singledispatch
def describe(value: object) -> str:
    return f"something: {value!r}"


@describe.register
def _(value: int) -> str:
    return f"an integer with {len(str(abs(value)))} digit(s)"


@describe.register
def _(value: list) -> str:
    return f"a list of {len(value)} item(s)"


def timed(func):
    @wraps(func)  # keep the original name and docstring
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.3f}s")
        return result

    return wrapper


def main() -> None:
    print(fib(90))
    print(fib.cache_info())

    start = time.perf_counter()
    for _ in range(3):
        slow_square(12)
    print(f"3 calls, {CALLS['slow_square']} real, {time.perf_counter() - start:.2f}s")

    print(square(9), cube(2))
    print_error("disk almost full")
    print(product([1, 2, 3, 4, 5]))
    print(sorted(["banana", "Apple", "cherry"], key=str.lower))
    people = [("Asha", 31), ("Ravi", 25)]
    print(sorted(people, key=operator.itemgetter(1)))
    print(describe(2026), "|", describe([1, 2]), "|", describe("hi"))


if __name__ == "__main__":
    main()
