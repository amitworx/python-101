"""Chapter 15.4: walking through pages of results, and surviving rate limits.

Run it:
    uv run chapters/ch15-web-and-apis/04-pagination-and-retries/main.py
"""

import time
from collections.abc import Callable, Iterator

import httpx

RETRY_STATUSES = {429, 500, 502, 503, 504}


def fake_issue_tracker(
    total: int = 23, fail_first: int = 0
) -> Callable[[httpx.Request], httpx.Response]:
    """An API with page-numbered results, a Link header, and optional rate limiting."""
    issues = [{"id": n, "title": f"Issue {n}"} for n in range(1, total + 1)]
    state = {"calls": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        state["calls"] += 1
        if state["calls"] <= fail_first:
            return httpx.Response(
                429, headers={"Retry-After": "1"}, json={"message": "slow down"}
            )
        page = int(request.url.params.get("page", 1))
        per_page = int(request.url.params.get("per_page", 10))
        start = (page - 1) * per_page
        headers = {}
        if start + per_page < len(issues):
            next_url = request.url.copy_merge_params({"page": page + 1})
            headers["Link"] = f'<{next_url}>; rel="next"'
        return httpx.Response(
            200, json=issues[start : start + per_page], headers=headers
        )

    return handler


def send_with_retry(
    client: httpx.Client,
    request: httpx.Request,
    attempts: int = 4,
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    for attempt in range(1, attempts + 1):
        try:
            response = client.send(request)
        except httpx.TransportError:  # connection problems and timeouts
            if attempt == attempts:
                raise
            sleep(2 ** (attempt - 1))
            continue
        if response.status_code not in RETRY_STATUSES or attempt == attempts:
            return response
        wait = float(response.headers.get("Retry-After", 2 ** (attempt - 1)))
        sleep(min(wait, 30))
    raise AssertionError("unreachable")


def paginate(
    client: httpx.Client, url: str, per_page: int = 10, **kwargs
) -> Iterator[dict]:
    """Yield every item from every page, following Link: rel="next" headers."""
    next_url: str | None = url
    params: dict | None = {"per_page": per_page}
    while next_url:
        response = send_with_retry(
            client, client.build_request("GET", next_url, params=params), **kwargs
        )
        response.raise_for_status()
        yield from response.json()
        next_url = response.links.get("next", {}).get("url")
        params = None  # the next URL already contains them


def main() -> None:
    waits: list[float] = []
    transport = httpx.MockTransport(fake_issue_tracker(total=23, fail_first=2))
    with httpx.Client(
        base_url="https://tracker.example", transport=transport
    ) as client:
        issues = list(paginate(client, "/issues", per_page=10, sleep=waits.append))
    print(len(issues), "issues;", issues[0]["title"], "...", issues[-1]["title"])
    print("waited:", waits)


if __name__ == "__main__":
    main()
