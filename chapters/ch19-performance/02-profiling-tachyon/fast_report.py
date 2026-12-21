"""Chapter 19.2: the same report after profiling showed where the time went.

Run it:
    uv run chapters/ch19-performance/02-profiling-tachyon/fast_report.py
"""

import re
import time
from collections import Counter

from logdata import make_log

LINE = re.compile(r'^(\S+) .*?"GET (\S+) HTTP/1\.1" (\d{3}) (\d+)$')  # compiled once


def build_report(lines: list[str]) -> str:
    unique_ips: set[str] = (
        set()
    )  # a set: membership checks take the same time however big it gets
    errors = 0
    total_bytes = 0
    hits: Counter[str] = Counter()
    match = LINE.match  # look the method up once, outside the loop
    for line in lines:
        m = match(line)
        assert m is not None
        ip, path, status, size = m.groups()
        unique_ips.add(ip)
        if status[0] == "5":
            errors += 1
        total_bytes += int(size)
        hits[path] += 1
    parts = [
        f"requests: {len(lines)}",
        f"unique visitors: {len(unique_ips)}",
        f"server errors: {errors}",
        f"data sent: {total_bytes / 1e6:.1f} MB",
        *(f"  {count:>6}  {path}" for path, count in hits.most_common(3)),
    ]
    return "\n".join(parts) + "\n"


def main() -> None:
    lines = make_log()
    start = time.perf_counter()
    report = build_report(lines)
    print(report, end="")
    print(f"took {time.perf_counter() - start:.3f} s")


if __name__ == "__main__":
    main()
