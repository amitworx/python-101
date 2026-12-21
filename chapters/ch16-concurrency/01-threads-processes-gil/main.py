"""Chapter 16.1: threads, processes and the GIL — measured, not just explained.

Run it:
    uv run chapters/ch16-concurrency/01-threads-processes-gil/main.py
"""

import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

from workloads import count_primes, fake_download


def timed(label: str, func: Callable[[], object]) -> float:
    start = time.perf_counter()
    func()
    elapsed = time.perf_counter() - start
    print(f"  {label:<22} {elapsed:5.2f}s")
    return elapsed


def run_sequential(func: Callable[[int], int], items: list[int]) -> list[int]:
    return [func(i) for i in items]


def run_threads(func: Callable[[int], int], items: list[int]) -> list[int]:
    with ThreadPoolExecutor(max_workers=len(items)) as pool:
        return list(pool.map(func, items))


def run_processes(func: Callable[[int], int], items: list[int]) -> list[int]:
    with ProcessPoolExecutor() as pool:
        return list(pool.map(func, items))


class Counter:
    """Shared state between threads needs a lock."""

    def __init__(self) -> None:
        self.value = 0
        self._lock = threading.Lock()

    def add_unsafe(self, times: int) -> None:
        for _ in range(times):
            current = self.value
            time.sleep(0)  # give other threads a chance to run right here
            self.value = current + 1

    def add_safe(self, times: int) -> None:
        for _ in range(times):
            with self._lock:
                current = self.value
                time.sleep(0)
                self.value = current + 1


def race(method: str, threads: int = 4, times: int = 1000) -> int:
    counter = Counter()
    workers = [
        threading.Thread(target=getattr(counter, method), args=(times,))
        for _ in range(threads)
    ]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    return counter.value


def main() -> None:
    gil = getattr(sys, "_is_gil_enabled", lambda: True)()
    print(f"Python {sys.version.split()[0]}, GIL enabled: {gil}\n")
    print("I/O-bound: 8 downloads of 0.2s each")
    timed("one after another", lambda: run_sequential(fake_download, list(range(8))))
    timed("8 threads", lambda: run_threads(fake_download, list(range(8))))

    jobs = [200_000] * 4
    print("\nCPU-bound: count primes below 200,000, four times")
    timed("one after another", lambda: run_sequential(count_primes, jobs))
    timed("4 threads", lambda: run_threads(count_primes, jobs))
    timed("4 processes", lambda: run_processes(count_primes, jobs))

    print("\nShared counter, 4 threads x 1000 increments (should be 4000)")
    print("  without a lock:", race("add_unsafe"))
    print("  with a lock:   ", race("add_safe"))


if __name__ == "__main__":
    main()
