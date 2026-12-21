"""Exercise 16.3: an async rate limiter — at most `rate` calls per second, evenly spaced."""

import asyncio


class RateLimiter:
    def __init__(self, rate: float) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        self.interval = 1 / rate
        self._next_slot = 0.0
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:  # one caller at a time claims the next slot
            loop = asyncio.get_running_loop()
            now = loop.time()
            slot = max(now, self._next_slot)
            self._next_slot = slot + self.interval
        await asyncio.sleep(slot - now)

    async def __aenter__(self) -> RateLimiter:
        await self.wait()
        return self

    async def __aexit__(self, *exc: object) -> None:
        return None


async def demo(calls: int, rate: float) -> list[float]:
    limiter = RateLimiter(rate)
    loop = asyncio.get_running_loop()
    start = loop.time()
    times: list[float] = []

    async def call() -> None:
        async with limiter:
            times.append(round(loop.time() - start, 2))

    async with asyncio.TaskGroup() as group:
        for _ in range(calls):
            group.create_task(call())
    return times


if __name__ == "__main__":
    print(asyncio.run(demo(6, rate=5)))
