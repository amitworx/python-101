"""Chapter 16.6 mini project: a polite, concurrent URL fetcher.

Fetches many URLs at once with asyncio and httpx, but:
- never more than `concurrency` requests at a time (overall), and `per_host` per site;
- each request has a timeout, and temporary failures are retried with backoff;
- one failure never stops the others; you get a report of everything.

Run it (uses a simulated internet, so it works offline):
    uv run chapters/ch16-concurrency/06-project-concurrent-fetcher/fetcher.py
"""

import asyncio
import random
import time
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from urllib.parse import urlsplit

import httpx

RETRY_STATUSES = {429, 500, 502, 503, 504}


@dataclass
class Result:
    url: str
    status: int | None = None
    size: int = 0
    seconds: float = 0.0
    attempts: int = 0
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and self.status < 400


@dataclass
class Fetcher:
    client: httpx.AsyncClient
    concurrency: int = 10
    per_host: int = 2
    timeout: float = 5.0
    attempts: int = 3
    backoff: float = 0.5
    on_result: Callable[[Result], None] | None = None
    _global: asyncio.Semaphore = field(init=False)
    _hosts: defaultdict[str, asyncio.Semaphore] = field(init=False)

    def __post_init__(self) -> None:
        if self.concurrency < 1 or self.per_host < 1 or self.attempts < 1:
            raise ValueError("concurrency, per_host and attempts must be at least 1")
        self._global = asyncio.Semaphore(self.concurrency)
        self._hosts = defaultdict(lambda: asyncio.Semaphore(self.per_host))

    async def fetch_one(self, url: str) -> Result:
        result = Result(url)
        start = time.perf_counter()
        host = urlsplit(url).netloc
        for attempt in range(1, self.attempts + 1):
            result.attempts = attempt
            try:
                async with (
                    self._global,
                    self._hosts[host],
                    asyncio.timeout(self.timeout),
                ):
                    response = await self.client.get(url)
                result.status, result.size, result.error = (
                    response.status_code,
                    len(response.content),
                    None,
                )
                if response.status_code not in RETRY_STATUSES:
                    if response.status_code >= 400:
                        result.error = f"HTTP {response.status_code}"
                    break
                result.error = f"HTTP {response.status_code}"
            except TimeoutError:
                result.error = f"timed out after {self.timeout}s"
            except httpx.TransportError as error:
                result.error = f"{type(error).__name__}: {error}"
            if attempt < self.attempts:
                await asyncio.sleep(
                    self.backoff * 2 ** (attempt - 1)
                )  # outside the semaphores
        result.seconds = round(time.perf_counter() - start, 2)
        if self.on_result:
            self.on_result(result)
        return result

    async def fetch_all(self, urls: Iterable[str]) -> list[Result]:
        async with asyncio.TaskGroup() as group:
            tasks = [
                group.create_task(self.fetch_one(u)) for u in dict.fromkeys(urls)
            ]  # no duplicates
        return [t.result() for t in tasks]


def report(results: list[Result], elapsed: float) -> str:
    ok = [r for r in results if r.ok]
    lines = [
        f"{'✓' if r.ok else '✗'} {r.status or '---'} {r.url:<34} {r.size:>6} B  {r.seconds:>4.2f}s"
        + (f"  [{r.attempts} attempts]" if r.attempts > 1 else "")
        + (f"  {r.error}" if not r.ok else "")
        for r in results
    ]
    lines.append(
        f"\n{len(ok)}/{len(results)} succeeded, {sum(r.size for r in ok):,} bytes in {elapsed:.2f}s"
    )
    return "\n".join(lines)


def simulated_internet(seed: int = 7) -> httpx.MockTransport:
    """Pages with realistic delays, one slow site, one flaky site and one dead one."""
    rng = random.Random(seed)
    flaky_calls: defaultdict[str, int] = defaultdict(int)

    async def handler(request: httpx.Request) -> httpx.Response:
        host, path = request.url.host, request.url.path
        if host == "dead.example":
            raise httpx.ConnectError("connection refused", request=request)
        if host == "slow.example":
            await asyncio.sleep(10)
        if host == "flaky.example":
            flaky_calls[path] += 1
            if flaky_calls[path] < 3:
                return httpx.Response(503)
        await asyncio.sleep(rng.uniform(0.2, 0.6))
        if path.endswith("missing"):
            return httpx.Response(404)
        return httpx.Response(200, text="x" * rng.randint(2_000, 20_000))

    return httpx.MockTransport(handler)


URLS = [
    *(f"https://news.example/story/{n}" for n in range(1, 7)),
    *(f"https://docs.example/page/{n}" for n in range(1, 5)),
    "https://docs.example/page/missing",
    "https://flaky.example/api",
    "https://slow.example/report",
    "https://dead.example/",
]


async def demo() -> None:
    async with httpx.AsyncClient(transport=simulated_internet()) as client:
        fetcher = Fetcher(client, concurrency=8, per_host=3, timeout=2, backoff=0.2)
        start = time.perf_counter()
        results = await fetcher.fetch_all(URLS)
        print(report(results, time.perf_counter() - start))


if __name__ == "__main__":
    asyncio.run(demo())
