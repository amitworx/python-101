"""Exercise 16.4: ask several mirrors, keep the first good answer, cancel the rest."""

import asyncio
from collections.abc import Awaitable, Callable


async def first_success[T](
    sources: dict[str, Callable[[], Awaitable[T]]],
) -> tuple[str, T]:
    tasks = {asyncio.create_task(fetch()): name for name, fetch in sources.items()}
    errors = []
    try:
        # As an *async* iterator, as_completed (3.13+) yields the original tasks.
        async for task in asyncio.as_completed(tasks):
            try:
                return tasks[task], task.result()
            except Exception as error:  # this mirror failed; wait for the next
                errors.append(error)
        raise ExceptionGroup("every source failed", errors)
    finally:
        for task in tasks:
            task.cancel()  # stop the slower ones; harmless for finished tasks


async def mirror(delay: float, answer: str | None) -> str:
    await asyncio.sleep(delay)
    if answer is None:
        raise ConnectionError("mirror down")
    return answer


if __name__ == "__main__":
    sources = {
        "india": lambda: mirror(0.3, "file v2"),
        "europe": lambda: mirror(0.1, None),
        "us": lambda: mirror(0.5, "file v2"),
    }
    print(asyncio.run(first_success(sources)))
