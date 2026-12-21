"""Exercise 11.4: one Stopwatch that works as a `with` block AND as a decorator."""

import time
from contextlib import ContextDecorator


class Stopwatch(ContextDecorator):
    def __init__(self, label: str, clock=time.perf_counter, out=print) -> None:
        self.label = label
        self.clock = clock
        self.out = out
        self.laps: list[float] = []

    def __enter__(self) -> Stopwatch:
        self.start = self.clock()
        return self

    def __exit__(self, *exc) -> bool:
        elapsed = self.clock() - self.start
        self.laps.append(elapsed)
        self.out(f"{self.label}: {elapsed * 1000:.1f} ms")
        return False


if __name__ == "__main__":
    with Stopwatch("block"):
        sum(range(100_000))

    @Stopwatch("function")
    def work() -> int:
        return sum(range(200_000))

    work()
    work()
