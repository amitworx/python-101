"""Chapter 11.6 mini project: a retry decorator with exponential backoff and jitter.

Network calls fail for temporary reasons: a timeout, a busy server (HTTP 429/503).
Retrying immediately makes things worse, so we wait longer after each failure:
1s, 2s, 4s, 8s... plus a little randomness ("jitter") so many clients don't retry
at the same moment. You'll use this in Chapters 15 and 21.

Run it:
    uv run chapters/ch11-functional-tools/06-project-retry-decorator/retry.py
"""

import logging
import random
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import wraps

log = logging.getLogger("retry")


class TemporaryError(Exception):
    """Something that may work if we try again (timeout, rate limit, server busy)."""


class PermanentError(Exception):
    """Something that won't fix itself (bad API key, invalid request)."""


@dataclass
class RetryPolicy:
    attempts: int = 4
    base_delay: float = 1.0
    max_delay: float = 30.0
    jitter: float = 0.1  # up to ±10% randomness
    retry_on: tuple[type[BaseException], ...] = (
        TemporaryError,
        TimeoutError,
        ConnectionError,
    )
    sleep: Callable[[float], None] = field(default=time.sleep, repr=False)
    rng: random.Random = field(default_factory=random.Random, repr=False)

    def delay(self, attempt: int) -> float:
        """Delay before retry number `attempt` (1-based)."""
        raw = min(self.max_delay, self.base_delay * 2 ** (attempt - 1))
        spread = raw * self.jitter
        return round(min(self.max_delay, raw + self.rng.uniform(-spread, spread)), 3)


def retry[**P, R](
    policy: RetryPolicy | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    policy = policy or RetryPolicy()

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, policy.attempts + 1):
                try:
                    return func(*args, **kwargs)
                except policy.retry_on as error:
                    if attempt == policy.attempts:
                        log.error(
                            "%s failed after %d attempts: %s",
                            func.__name__,
                            attempt,
                            error,
                        )
                        raise
                    wait = policy.delay(attempt)
                    log.warning(
                        "%s attempt %d failed (%s); retrying in %.2fs",
                        func.__name__,
                        attempt,
                        error,
                        wait,
                    )
                    policy.sleep(wait)
            raise AssertionError("unreachable")

        return wrapper

    return decorator


class FlakyService:
    """Fails a set number of times, then succeeds: a stand-in for a real API."""

    def __init__(self, failures: int, error: type[Exception] = TemporaryError) -> None:
        self.failures = failures
        self.error = error
        self.calls = 0

    def fetch(self, item: str) -> str:
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error(f"server busy (call {self.calls})")
        return f"data for {item}"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(message)s")
    policy = RetryPolicy(attempts=4, base_delay=0.1, rng=random.Random(42))

    service = FlakyService(failures=2)
    fetch = retry(policy)(service.fetch)
    print(fetch("prices"), f"after {service.calls} calls")

    broken = FlakyService(failures=10)
    try:
        retry(policy)(broken.fetch)("prices")
    except TemporaryError as error:
        print("gave up:", error)

    bad_key = FlakyService(failures=1, error=PermanentError)
    try:
        retry(policy)(bad_key.fetch)("prices")
    except PermanentError as error:
        print(f"not retried: {error} ({bad_key.calls} call)")

    one_policy = RetryPolicy(rng=random.Random(1))
    print("delays:", [one_policy.delay(n) for n in range(1, 8)])


if __name__ == "__main__":
    main()
