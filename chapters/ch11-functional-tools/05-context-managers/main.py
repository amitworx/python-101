"""Chapter 11.5: context managers — setup and guaranteed clean-up with `with`.

Run it:
    uv run chapters/ch11-functional-tools/05-context-managers/main.py
"""

import os
import time
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path


class Timer:
    """A class-based context manager: __enter__ and __exit__."""

    def __init__(self, label: str) -> None:
        self.label = label
        self.elapsed = 0.0

    def __enter__(self) -> Timer:
        self.start = time.perf_counter()
        return self  # this is what `as` receives

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.elapsed = time.perf_counter() - self.start
        status = "failed" if exc_type else "ok"
        print(f"[{self.label}] {status} in {self.elapsed:.3f}s")
        return False  # don't swallow the exception


@contextmanager
def env_var(name: str, value: str) -> Iterator[None]:
    """Set an environment variable for the duration of a block, then restore it."""
    old = os.environ.get(name)
    os.environ[name] = value
    try:
        yield
    finally:
        if old is None:
            del os.environ[name]
        else:
            os.environ[name] = old


@contextmanager
def atomic_write(path: Path) -> Iterator:
    """Write to a temporary file and only replace the real one if nothing failed."""
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8") as file:
        try:
            yield file
        except BaseException:
            file.close()
            temp.unlink()
            raise
    temp.replace(path)


def main() -> None:
    with Timer("sum") as t:
        total = sum(range(2_000_000))
    print(total, t.elapsed > 0)

    try:
        with Timer("divide"):
            _ = 1 / 0
    except ZeroDivisionError:
        print("the error still reached us")

    with env_var("APP_MODE", "test"):
        print("inside:", os.environ["APP_MODE"])
    print("after:", os.environ.get("APP_MODE"))

    with suppress(FileNotFoundError):
        Path("no-such-file.txt").unlink()
    print("suppress: carried on")

    target = Path("settings.txt")
    with atomic_write(target) as f:
        f.write("theme=dark\n")
    try:
        with atomic_write(target) as f:
            f.write("theme=")
            raise RuntimeError("crashed half way")
    except RuntimeError:
        pass
    print("file still says:", target.read_text(encoding="utf-8").strip())
    target.unlink()

    with ExitStack() as stack:
        timers = [stack.enter_context(Timer(f"t{n}")) for n in range(2)]
        print(len(timers), "timers open")


if __name__ == "__main__":
    main()
