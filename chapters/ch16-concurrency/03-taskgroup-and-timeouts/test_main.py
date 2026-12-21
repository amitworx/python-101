import asyncio

import pytest
from main import all_or_nothing, cancellable, limited, tolerant, with_deadline


def test_task_group_success():
    assert asyncio.run(all_or_nothing([("x", 0, False), ("y", 0, False)])) == [
        "x: ok",
        "y: ok",
    ]


def test_task_group_failure_is_an_exception_group():
    with pytest.raises(ExceptionGroup) as info:
        asyncio.run(all_or_nothing([("x", 0.01, True), ("slow", 5, False)]))
    assert info.group_contains(ConnectionError)


def test_timeout():
    assert asyncio.run(with_deadline(0.05, 0)) == "slow-service: ok"
    assert asyncio.run(with_deadline(0.05, 5)) == "gave up after 0.05s"


def test_semaphore_limits_concurrency():
    done, peak = asyncio.run(limited(15, 4))
    assert done == 15 and peak == 4


def test_tolerant():
    assert asyncio.run(tolerant([("a", 0, True)])) == ["error: a unreachable"]


def test_cancel(capsys):
    async def go():
        t = asyncio.create_task(cancellable())
        await asyncio.sleep(0.01)
        t.cancel()
        with pytest.raises(asyncio.CancelledError):
            await t

    asyncio.run(go())
    assert "cleaning up" in capsys.readouterr().out
