import asyncio
import time

import main


def test_gather_runs_together(monkeypatch):
    monkeypatch.setattr(main, "log", lambda message: None)
    real_sleep = asyncio.sleep

    async def fast_sleep(seconds, result=None):
        return await real_sleep(seconds / 100, result)

    monkeypatch.setattr(main.asyncio, "sleep", fast_sleep)
    start = time.perf_counter()
    assert asyncio.run(main.breakfast_together()) == ["hot water", "toast", "egg"]
    together = time.perf_counter() - start
    start = time.perf_counter()
    asyncio.run(main.breakfast_one_at_a_time())
    one_by_one = time.perf_counter() - start
    assert together < one_by_one * 0.7  # ~0.03s versus ~0.075s


def test_calling_a_coroutine_function_runs_nothing():
    coro = main.boil_water()
    assert asyncio.iscoroutine(coro)
    coro.close()  # never awaited: tidy up to avoid a warning


def test_async_generator():
    async def collect():
        return [n async for n in main.ticker(3, 0)]

    assert asyncio.run(collect()) == [1, 2, 3]
