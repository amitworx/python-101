"""Chapter 16.3: structured concurrency — TaskGroup, timeouts, limits and cancellation.

Run it:
    uv run chapters/ch16-concurrency/03-taskgroup-and-timeouts/main.py
"""

import asyncio
import random


async def fetch(name: str, delay: float, fail: bool = False) -> str:
    await asyncio.sleep(delay)
    if fail:
        raise ConnectionError(f"{name} unreachable")
    return f"{name}: ok"


async def all_or_nothing(jobs: list[tuple[str, float, bool]]) -> list[str]:
    """If any task fails, the TaskGroup cancels the others and raises an ExceptionGroup."""
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(*job)) for job in jobs]
    return [t.result() for t in tasks]


async def with_deadline(seconds: float, delay: float) -> str:
    try:
        async with asyncio.timeout(seconds):
            return await fetch("slow-service", delay)
    except TimeoutError:
        return f"gave up after {seconds}s"


async def limited(n_jobs: int, limit: int) -> tuple[int, int]:
    """Run many jobs but never more than `limit` at once. Returns (done, peak)."""
    semaphore = asyncio.Semaphore(limit)
    running = peak = done = 0

    async def job(i: int) -> None:
        nonlocal running, peak, done
        async with semaphore:
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(random.uniform(0.01, 0.05))
            running -= 1
            done += 1

    async with asyncio.TaskGroup() as group:
        for i in range(n_jobs):
            group.create_task(job(i))
    return done, peak


async def tolerant(jobs: list[tuple[str, float, bool]]) -> list[str]:
    """Keep the successes, report the failures: gather(return_exceptions=True)."""
    results = await asyncio.gather(*(fetch(*j) for j in jobs), return_exceptions=True)
    return [r if isinstance(r, str) else f"error: {r}" for r in results]


async def cancellable() -> str:
    try:
        await asyncio.sleep(10)
        return "finished"
    except asyncio.CancelledError:
        print("  cleaning up after cancel")
        raise  # always re-raise CancelledError


async def demo() -> None:
    print(await all_or_nothing([("a", 0.1, False), ("b", 0.2, False)]))
    try:
        await all_or_nothing([("a", 0.1, False), ("b", 0.05, True), ("c", 1.0, False)])
    except* ConnectionError as group:
        print("failed:", [str(e) for e in group.exceptions])

    print(await with_deadline(0.2, delay=0.1))
    print(await with_deadline(0.2, delay=5))
    print("done, peak:", await limited(20, limit=3))
    print(await tolerant([("a", 0.1, False), ("b", 0.1, True)]))

    task = asyncio.create_task(cancellable())
    await asyncio.sleep(0.1)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("  task cancelled:", task.cancelled())


if __name__ == "__main__":
    asyncio.run(demo())
