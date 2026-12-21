"""Exercise 16.2: several async timers; report them in the order they finish."""

import asyncio


async def timer(name: str, seconds: float) -> str:
    await asyncio.sleep(seconds)
    return name


async def finish_order(timers: dict[str, float]) -> list[str]:
    order = []
    for next_done in asyncio.as_completed([timer(n, s) for n, s in timers.items()]):
        order.append(await next_done)
    return order


if __name__ == "__main__":
    print(asyncio.run(finish_order({"tea": 0.3, "eggs": 0.5, "toast": 0.2})))
