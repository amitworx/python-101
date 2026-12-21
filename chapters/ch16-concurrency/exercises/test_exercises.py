import asyncio
import csv
import itertools

import httpx
import pytest
from ex1_word_count import count_all
from ex2_timers import finish_order
from ex3_rate_limiter import RateLimiter, demo
from ex4_fastest_mirror import first_success, mirror
from ex5_fetch_list import fetch_to_csv, read_urls


def test_word_count(tmp_path):
    paths = []
    for n, text in enumerate(["the cat", "The dog and the cat", "Don't panic"]):
        p = tmp_path / f"{n}.txt"
        p.write_text(text)
        paths.append(p)
    counts = count_all(paths)
    assert counts["the"] == 3 and counts["cat"] == 2 and counts["don't"] == 1


def test_finish_order():
    assert asyncio.run(finish_order({"a": 0.03, "b": 0.01, "c": 0.02})) == [
        "b",
        "c",
        "a",
    ]


def test_rate_limiter_spacing():
    times = asyncio.run(demo(5, rate=20))  # one every 0.05s
    gaps = [b - a for a, b in itertools.pairwise(times)]
    assert all(g >= 0.04 for g in gaps)
    with pytest.raises(ValueError):
        RateLimiter(0)


def test_first_success_skips_failures_and_cancels_rest():
    cancelled = []

    async def slow():
        try:
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            cancelled.append(True)
            raise

    sources = {
        "down": lambda: mirror(0.01, None),
        "fast": lambda: mirror(0.03, "ok"),
        "slow": slow,
    }

    async def go():
        winner = await first_success(sources)
        await asyncio.sleep(0)  # let the cancellation be delivered
        return winner

    assert asyncio.run(go()) == ("fast", "ok")
    assert cancelled == [True]


def test_all_fail():
    with pytest.raises(ExceptionGroup):
        asyncio.run(first_success({"a": lambda: mirror(0, None)}))


def test_fetch_to_csv(tmp_path):
    urls = tmp_path / "urls.txt"
    urls.write_text("# my sites\nhttps://a.example/\n\nhttps://b.example/missing\n")
    assert read_urls(urls) == ["https://a.example/", "https://b.example/missing"]

    def handler(request):
        return httpx.Response(404 if "missing" in request.url.path else 200, text="hi")

    out = tmp_path / "report.csv"
    assert asyncio.run(fetch_to_csv(urls, out, httpx.MockTransport(handler))) == 1
    rows = list(csv.DictReader(out.open()))
    assert [r["status"] for r in rows] == ["200", "404"] and rows[1][
        "error"
    ] == "HTTP 404"
