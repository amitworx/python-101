"""Exercise 11.3: write your own caching decorator (what functools.cache does)."""

from functools import wraps


def memoize(func):
    cache: dict = {}

    @wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        else:
            wrapper.hits += 1
        return cache[args]

    wrapper.hits = 0
    wrapper.cache = cache
    return wrapper


@memoize
def ways_to_climb(steps: int) -> int:
    """Ways to climb `steps` stairs taking 1 or 2 at a time."""
    if steps <= 1:
        return 1
    return ways_to_climb(steps - 1) + ways_to_climb(steps - 2)


if __name__ == "__main__":
    print(ways_to_climb(50), "hits:", ways_to_climb.hits)
