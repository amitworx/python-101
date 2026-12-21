"""Make a reproducible web-server access log for the profiling examples."""

import random

PATHS = [
    "/",
    "/books",
    "/books/42",
    "/cart",
    "/checkout",
    "/search?q=python",
    "/login",
    "/static/app.js",
]
STATUSES = [200] * 17 + [301, 404, 500]


def make_log(lines: int = 60_000, seed: int = 19) -> list[str]:
    rng = random.Random(seed)
    ips = [
        f"10.{rng.randrange(256)}.{rng.randrange(256)}.{rng.randrange(1, 255)}"
        for _ in range(3_000)
    ]
    out = []
    for i in range(lines):
        ip = rng.choice(ips)
        path = rng.choice(PATHS)
        status = rng.choice(STATUSES)
        size = rng.randrange(200, 50_000)
        out.append(
            f'{ip} - - [21/Dec/2026:10:{i // 1000 % 60:02d}:{i % 60:02d} +0530] "GET {path} HTTP/1.1" {status} {size}'
        )
    return out
