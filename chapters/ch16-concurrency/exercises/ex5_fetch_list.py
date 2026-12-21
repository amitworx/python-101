"""Exercise 16.5: fetch every URL listed in a text file and save a CSV report."""

import csv
import importlib.util
from pathlib import Path

import httpx

_path = Path(__file__).parents[1] / "06-project-concurrent-fetcher" / "fetcher.py"
_spec = importlib.util.spec_from_file_location("fetcher_project", _path)
fetcher = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fetcher)


def read_urls(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.lstrip().startswith("#")
    ]


async def fetch_to_csv(
    url_file: Path, out: Path, transport: httpx.AsyncBaseTransport | None = None
) -> int:
    urls = read_urls(url_file)
    async with httpx.AsyncClient(transport=transport, follow_redirects=True) as client:
        results = await fetcher.Fetcher(client, backoff=0.1).fetch_all(urls)
    with out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["url", "ok", "status", "bytes", "seconds", "attempts", "error"]
        )
        for r in results:
            writer.writerow(
                [
                    r.url,
                    r.ok,
                    r.status or "",
                    r.size,
                    r.seconds,
                    r.attempts,
                    r.error or "",
                ]
            )
    return sum(r.ok for r in results)
