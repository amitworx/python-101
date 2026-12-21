"""Chapter 16.2: asyncio basics — coroutines, await, gather and tasks.

Run it:
    uv run chapters/ch16-concurrency/02-asyncio-basics/main.py
"""

import asyncio
import time
from collections.abc import AsyncIterator

START = time.perf_counter()


def log(message: str) -> None:
    print(f"[{time.perf_counter() - START:4.1f}s] {message}")


async def boil_water() -> str:
    log("kettle on")
    await asyncio.sleep(3)  # while we wait, other coroutines can run
    log("water boiled")
    return "hot water"


async def make_toast() -> str:
    log("bread in toaster")
    await asyncio.sleep(2)
    log("toast popped")
    return "toast"


async def fry_egg() -> str:
    log("egg in pan")
    await asyncio.sleep(2.5)
    log("egg done")
    return "egg"


async def breakfast_one_at_a_time() -> list[str]:
    return [await boil_water(), await make_toast(), await fry_egg()]


async def breakfast_together() -> list[str]:
    return await asyncio.gather(boil_water(), make_toast(), fry_egg())


async def ticker(count: int, every: float) -> AsyncIterator[int]:
    """An async generator: yields values over time (like a streamed LLM reply)."""
    for n in range(1, count + 1):
        await asyncio.sleep(every)
        yield n


async def background_task_demo() -> list[int]:
    task = asyncio.create_task(asyncio.sleep(1, result="background done"))  # starts now
    got = [n async for n in ticker(3, 0.2)]  # runs while the task waits
    log(await task)
    return got


def main() -> None:
    global START
    START = time.perf_counter()
    print("One at a time:")
    print(asyncio.run(breakfast_one_at_a_time()))
    START = time.perf_counter()
    print("\nTogether with gather():")
    print(asyncio.run(breakfast_together()))
    START = time.perf_counter()
    print("\nAsync generator plus a background task:")
    print(asyncio.run(background_task_demo()))


if __name__ == "__main__":
    main()
