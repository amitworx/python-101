"""Exercise 15.4: cursor pagination ({"data": [...], "next_cursor": "..."})."""

from collections.abc import Iterator

import httpx


def paginate_cursor(client: httpx.Client, url: str, limit: int = 50) -> Iterator[dict]:
    cursor: str | None = None
    while True:
        params: dict[str, str | int] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        response = client.get(url, params=params)
        response.raise_for_status()
        body = response.json()
        yield from body["data"]
        cursor = body.get("next_cursor")
        if not cursor:
            return


def fake_cursor_api(total: int) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        start = int(request.url.params.get("cursor", "item-0").split("-")[1])
        limit = int(request.url.params["limit"])
        end = min(start + limit, total)
        nxt = f"item-{end}" if end < total else None
        return httpx.Response(
            200,
            json={"data": [{"n": n} for n in range(start, end)], "next_cursor": nxt},
        )

    return httpx.MockTransport(handler)


if __name__ == "__main__":
    with httpx.Client(
        base_url="https://x.example", transport=fake_cursor_api(120)
    ) as c:
        print(sum(1 for _ in paginate_cursor(c, "/events")))
