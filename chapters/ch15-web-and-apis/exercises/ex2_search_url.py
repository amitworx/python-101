"""Exercise 15.2: build URLs with query strings safely."""

import httpx


def search_url(
    base: str, query: str, page: int = 1, tags: list[str] | None = None
) -> str:
    params: list[tuple[str, str | int]] = [("q", query), ("page", page)]
    params += [("tag", t) for t in tags or []]
    return str(httpx.URL(base, params=params))


if __name__ == "__main__":
    print(
        search_url(
            "https://shop.example/search", "tea & coffee", 2, ["organic", "50% off"]
        )
    )
