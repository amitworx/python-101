"""Chapter 16.5: free-threaded Python — threads without the GIL.

Run it on the normal build and on the free-threaded build, and compare:
    uv run chapters/ch16-concurrency/05-free-threading/main.py
    uv run --python 3.14t chapters/ch16-concurrency/05-free-threading/main.py
"""

import os
import sys
import sysconfig
import time
from concurrent.futures import ThreadPoolExecutor


def build_info() -> dict[str, object]:
    return {
        "version": sys.version.split()[0],
        "free-threaded build": bool(sysconfig.get_config_var("Py_GIL_DISABLED")),
        "GIL enabled now": sys._is_gil_enabled(),
        "CPU cores": os.cpu_count(),
    }


def busy_sum(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i % 7
    return total


def speedup(workers: int = 4, n: int = 2_000_000) -> tuple[float, float]:
    start = time.perf_counter()
    for _ in range(workers):
        busy_sum(n)
    sequential = time.perf_counter() - start

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(busy_sum, [n] * workers))
    threaded = time.perf_counter() - start
    return sequential, threaded


def main() -> None:
    for key, value in build_info().items():
        print(f"{key:<20} {value}")
    sequential, threaded = speedup()
    print(
        f"\n4 CPU-bound jobs: one after another {sequential:.2f}s, 4 threads {threaded:.2f}s"
    )
    print(f"speed-up: {sequential / threaded:.1f}x")


if __name__ == "__main__":
    main()
