"""Chapter 16.4: concurrent.futures — pools of workers with one simple interface.

Run it:
    uv run chapters/ch16-concurrency/04-concurrent-futures/main.py
"""

import time
from concurrent.futures import (
    Future,
    ProcessPoolExecutor,
    ThreadPoolExecutor,
    as_completed,
)

from hashing import checksum


def slow_lookup(word: str) -> tuple[str, int]:
    time.sleep(0.05 * len(word))  # longer words take longer
    return word, len(word)


def map_in_order(words: list[str]) -> list[tuple[str, int]]:
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(slow_lookup, words))  # results in input order


def first_finished(words: list[str]) -> list[str]:
    with ThreadPoolExecutor(max_workers=len(words)) as pool:
        futures: dict[Future[tuple[str, int]], str] = {
            pool.submit(slow_lookup, w): w for w in words
        }
        return [
            future.result()[0] for future in as_completed(futures)
        ]  # completion order


def checksums(chunks: list[bytes], workers: int | None = None) -> list[str]:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(checksum, chunks))


def safe_results(words: list[str]) -> dict[str, str]:
    def risky(word: str) -> str:
        if not word.isalpha():
            raise ValueError(f"bad word {word!r}")
        return word.upper()

    out = {}
    with ThreadPoolExecutor() as pool:
        futures = {pool.submit(risky, w): w for w in words}
        for future in as_completed(futures):
            word = futures[future]
            try:
                out[word] = future.result()  # re-raises the worker's exception here
            except ValueError as error:
                out[word] = f"error: {error}"
    return dict(sorted(out.items()))


def main() -> None:
    words = ["python", "ai", "concurrency", "gil"]
    print(map_in_order(words))
    print(first_finished(words))
    chunks = [bytes([n]) * 1000 for n in range(8)]
    start = time.perf_counter()
    print(checksums(chunks)[:3], f"{time.perf_counter() - start:.2f}s with processes")
    print(safe_results(["ok", "no way", "fine"]))


if __name__ == "__main__":
    main()
