"""Chapter 19.2: a log report that works, but slowly. Profile it to find out why.

Run it:
    uv run chapters/ch19-performance/02-profiling-tachyon/slow_report.py
"""

import re
import time

from logdata import make_log


def parse(line: str) -> tuple[str, str, int, int]:
    pattern = re.compile(r'^(\S+) .*?"GET (\S+) HTTP/1\.1" (\d{3}) (\d+)$')
    match = pattern.match(line)
    assert match is not None
    ip, path, status, size = match.groups()
    return ip, path, int(status), int(size)


def build_report(lines: list[str]) -> str:
    unique_ips: list[str] = []
    errors = 0
    total_bytes = 0
    hits: dict[str, int] = {}
    for line in lines:
        ip, path, status, size = parse(line)
        if ip not in unique_ips:  # a list: every check scans it from the start
            unique_ips.append(ip)
        if status >= 500:
            errors += 1
        total_bytes += size
        hits[path] = hits.get(path, 0) + 1
    report = ""
    report += f"requests: {len(lines)}\n"
    report += f"unique visitors: {len(unique_ips)}\n"
    report += f"server errors: {errors}\n"
    report += f"data sent: {total_bytes / 1e6:.1f} MB\n"
    for path in sorted(hits, key=lambda p: hits[p], reverse=True)[:3]:
        report += f"  {hits[path]:>6}  {path}\n"
    return report


def main() -> None:
    lines = make_log()
    start = time.perf_counter()
    report = build_report(lines)
    print(report, end="")
    print(f"took {time.perf_counter() - start:.2f} s")


if __name__ == "__main__":
    main()
