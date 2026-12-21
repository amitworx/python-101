import asyncio
from collections import defaultdict

import httpx
import pytest
from fetcher import Fetcher, Result, report


def run(coro):
    return asyncio.run(coro)


def tracking_transport(
    delay: float = 0.02, statuses: dict[str, list[int]] | None = None
):
    """Records the peak number of simultaneous requests, overall and per host."""
    state = {"now": 0, "peak": 0}
    per_host_now: defaultdict[str, int] = defaultdict(int)
    per_host_peak: defaultdict[str, int] = defaultdict(int)
    statuses = {k: list(v) for k, v in (statuses or {}).items()}

    async def handler(request):
        host = request.url.host
        state["now"] += 1
        per_host_now[host] += 1
        state["peak"] = max(state["peak"], state["now"])
        per_host_peak[host] = max(per_host_peak[host], per_host_now[host])
        try:
            await asyncio.sleep(delay)
            queue = statuses.get(str(request.url))
            return httpx.Response(queue.pop(0) if queue else 200, text="ok")
        finally:
            state["now"] -= 1
            per_host_now[host] -= 1

    return httpx.MockTransport(handler), state, per_host_peak


async def fetch(urls, transport, **options):
    async with httpx.AsyncClient(transport=transport) as client:
        return await Fetcher(client, **options).fetch_all(urls)


def test_limits_are_respected():
    urls = [f"https://h{n % 3}.example/{n}" for n in range(30)]
    transport, state, per_host = tracking_transport()
    results = run(fetch(urls, transport, concurrency=5, per_host=2))
    assert all(r.ok for r in results) and len(results) == 30
    assert state["peak"] == 5
    assert max(per_host.values()) == 2


def test_runs_concurrently():
    transport, _, _ = tracking_transport(delay=0.1)
    urls = [f"https://h{n}.example/" for n in range(10)]
    start = asyncio.run(_timed(fetch(urls, transport, concurrency=10)))
    assert start < 0.5  # ten 0.1s requests at once, not 1s in a row


async def _timed(coro):
    loop = asyncio.get_running_loop()
    t = loop.time()
    await coro
    return loop.time() - t


def test_retries_then_succeeds():
    url = "https://f.example/x"
    transport, _, _ = tracking_transport(statuses={url: [503, 503, 200]})
    (result,) = run(fetch([url], transport, backoff=0))
    assert result.ok and result.attempts == 3


def test_404_is_not_retried():
    url = "https://f.example/missing"
    transport, _, _ = tracking_transport(statuses={url: [404]})
    (result,) = run(fetch([url], transport, backoff=0))
    assert result.status == 404 and result.attempts == 1 and not result.ok
    assert result.error == "HTTP 404"


def test_timeouts_and_connection_errors_do_not_stop_others():
    async def handler(request):
        if request.url.host == "slow.example":
            await asyncio.sleep(5)
        if request.url.host == "dead.example":
            raise httpx.ConnectError("refused", request=request)
        return httpx.Response(200, text="fine")

    urls = ["https://slow.example/", "https://dead.example/", "https://good.example/"]
    results = run(
        fetch(urls, httpx.MockTransport(handler), timeout=0.05, attempts=2, backoff=0)
    )
    by_host = {r.url.split("/")[2]: r for r in results}
    assert by_host["slow.example"].error == "timed out after 0.05s"
    assert by_host["dead.example"].error.startswith("ConnectError")
    assert by_host["good.example"].ok


def test_duplicates_fetched_once_and_callback():
    seen = []
    transport, _, _ = tracking_transport()
    results = run(
        fetch(
            ["https://a.example/", "https://a.example/"],
            transport,
            on_result=seen.append,
        )
    )
    assert len(results) == 1 and seen == results


def test_report():
    text = report(
        [
            Result("https://a/", 200, 100, 0.1, 1),
            Result("https://b/", None, 0, 2.0, 3, "boom"),
        ],
        2.5,
    )
    assert text.splitlines()[-1] == "1/2 succeeded, 100 bytes in 2.50s"
    assert "[3 attempts]  boom" in text


@pytest.mark.parametrize("option", ["concurrency", "per_host", "attempts"])
def test_settings_are_validated(option):
    async def make():
        async with httpx.AsyncClient() as client:
            Fetcher(client, **{option: 0})

    with pytest.raises(ValueError):
        run(make())
