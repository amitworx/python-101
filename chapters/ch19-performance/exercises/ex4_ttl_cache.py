"""Exercise 19.4: a cache whose answers expire after `seconds`.

Useful for things like exchange rates: fine to reuse for a few minutes, wrong after a day.
"""

import functools
import time
from collections.abc import Callable, Hashable


def ttl_cache[R](
    seconds: float, clock: Callable[[], float] = time.monotonic
) -> Callable[[Callable[..., R]], Callable[..., R]]:
    def decorator(func: Callable[..., R]) -> Callable[..., R]:
        store: dict[Hashable, tuple[float, R]] = {}

        @functools.wraps(func)
        def wrapper(*args: Hashable) -> R:
            now = clock()
            if args in store:
                saved_at, value = store[args]
                if now - saved_at < seconds:
                    return value
            value = func(*args)
            store[args] = (now, value)
            return value

        wrapper.cache_clear = store.clear  # type: ignore[attr-defined]
        return wrapper

    return decorator
