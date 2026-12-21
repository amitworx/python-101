"""Chapter 11.4: decorators — functions that wrap functions.

Run it:
    uv run chapters/ch11-functional-tools/04-decorators/main.py
"""

import time
from collections.abc import Callable
from functools import wraps


def shout(func: Callable[..., str]) -> Callable[..., str]:
    """The simplest decorator: change the result."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper() + "!"

    return wrapper


@shout
def greet(name: str) -> str:
    """Say hello."""
    return f"hello, {name}"


def log_calls[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    """A fully typed decorator: keeps the wrapped function's signature for type checkers."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        shown = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
        print(f"→ {func.__name__}({', '.join(shown)})")
        result = func(*args, **kwargs)
        print(f"← {func.__name__} returned {result!r}")
        return result

    return wrapper


@log_calls
def add(a: int, b: int = 0) -> int:
    return a + b


def rate_limit(calls_per_second: float, clock=time.monotonic, sleep=time.sleep):
    """A decorator factory: takes settings and returns the real decorator."""
    gap = 1 / calls_per_second

    def decorator(func):
        last_call = [float("-inf")]

        @wraps(func)
        def wrapper(*args, **kwargs):
            wait = last_call[0] + gap - clock()
            if wait > 0:
                sleep(wait)
            last_call[0] = clock()
            return func(*args, **kwargs)

        return wrapper

    return decorator


REGISTRY: dict[str, Callable] = {}


def command(name: str):
    """A decorator that registers a function instead of wrapping it."""

    def decorator(func):
        REGISTRY[name] = func
        return func

    return decorator


@command("hello")
def hello_command() -> str:
    return "Hello from a registered command"


@command("time")
def time_command() -> str:
    return "It is always Python o'clock"


def main() -> None:
    print(greet("asha"), greet.__name__, greet.__doc__)
    add(2, b=3)

    @rate_limit(calls_per_second=5)
    def ping(n: int) -> int:
        return n

    start = time.perf_counter()
    for n in range(4):
        ping(n)
    print(f"4 calls at 5/second took {time.perf_counter() - start:.1f}s")

    for name, func in REGISTRY.items():
        print(f"{name}: {func()}")


if __name__ == "__main__":
    main()
