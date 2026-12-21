"""Functions run in worker processes live in their own module.

A process pool sends work to other processes by *name*, so the function must be
importable from a module (not defined in a script run as __main__ or in a test).
"""

import time


def fake_download(n: int) -> int:
    """I/O-bound: the program just waits (here, sleep stands in for the network)."""
    time.sleep(0.2)
    return n


def count_primes(limit: int) -> int:
    """CPU-bound: the processor is busy the whole time."""
    count = 0
    for n in range(2, limit):
        if all(n % d for d in range(2, int(n**0.5) + 1)):
            count += 1
    return count
