"""Exercise 18.3: a rate-limiting dependency.

Allow each API key at most `limit` requests per `window` seconds. Over the
limit, answer 429 Too Many Requests with a Retry-After header. Inject the
clock so the test doesn't have to wait.
"""

import time
from collections import defaultdict, deque
from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status


class RateLimiter:
    def __init__(
        self, limit: int, window: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.limit, self.window, self.clock = limit, window, clock
        self.hits: defaultdict[str, deque[float]] = defaultdict(deque)

    def __call__(
        self, x_api_key: Annotated[str, Header()]
    ) -> None:  # a class instance can be a dependency
        now = self.clock()
        hits = self.hits[x_api_key]
        while hits and hits[0] <= now - self.window:
            hits.popleft()  # forget requests that left the window
        if len(hits) >= self.limit:
            retry_after = int(hits[0] + self.window - now) + 1
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                "Too many requests",
                headers={"Retry-After": str(retry_after)},
            )
        hits.append(now)


def make_app(limiter: RateLimiter) -> FastAPI:
    app = FastAPI()

    @app.get("/data", dependencies=[Depends(limiter)])
    def data() -> dict[str, str]:
        return {"data": "here"}

    return app
