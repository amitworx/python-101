"""Exercise 4: a token-bucket rate limiter per API key, as a FastAPI dependency."""

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from fastapi import HTTPException, Request


@dataclass
class Bucket:
    tokens: float
    updated: float


@dataclass(eq=False)  # compared by identity, so FastAPI can use it as a dependency key
class RateLimiter:
    """Each key may make `burst` requests at once, refilled at `per_minute` a minute."""

    per_minute: float = 10
    burst: int = 5
    clock: Callable[[], float] = time.monotonic
    buckets: dict[str, Bucket] = field(default_factory=dict)

    def allow(self, key: str) -> bool:
        now = self.clock()
        bucket = self.buckets.setdefault(key, Bucket(self.burst, now))
        bucket.tokens = min(
            self.burst, bucket.tokens + (now - bucket.updated) * self.per_minute / 60
        )
        bucket.updated = now
        if bucket.tokens < 1:
            return False
        bucket.tokens -= 1
        return True

    def __call__(self, request: Request) -> None:
        key = request.headers.get(
            "X-API-Key", request.client.host if request.client else "unknown"
        )
        if not self.allow(key):
            raise HTTPException(429, "Too many requests", headers={"Retry-After": "6"})
