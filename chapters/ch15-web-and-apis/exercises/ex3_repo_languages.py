"""Exercise 15.3: count a user's repository languages across every page of results."""

import importlib.util
from collections import Counter
from pathlib import Path

import httpx

_path = Path(__file__).parents[1] / "04-pagination-and-retries" / "main.py"
_spec = importlib.util.spec_from_file_location("pagination", _path)
pagination = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pagination)


def language_counts(client: httpx.Client, user: str) -> list[tuple[str, int]]:
    repos = pagination.paginate(client, f"/users/{user}/repos", per_page=100)
    counts = Counter(
        repo.get("language") or "Unknown" for repo in repos if not repo.get("fork")
    )
    return counts.most_common()


def fake_github(repos: list[dict]) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params.get("page", 1))
        per_page = int(request.url.params.get("per_page", 30))
        chunk = repos[(page - 1) * per_page : page * per_page]
        headers = {}
        if page * per_page < len(repos):
            headers["Link"] = (
                f'<{request.url.copy_merge_params({"page": page + 1})}>; rel="next"'
            )
        return httpx.Response(200, json=chunk, headers=headers)

    return httpx.MockTransport(handler)


if __name__ == "__main__":
    repos = (
        [{"language": "Python"}] * 150
        + [{"language": "PHP"}] * 60
        + [{"language": None, "fork": True}]
    )
    with httpx.Client(
        base_url="https://api.github.com", transport=fake_github(repos)
    ) as c:
        print(language_counts(c, "someone"))
