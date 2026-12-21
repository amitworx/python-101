"""CPU-heavy work for the process pool, in its own importable module."""

import hashlib


def checksum(data: bytes, rounds: int = 20_000) -> str:
    """CPU-heavy: hash repeatedly (like processing a large file)."""
    digest = data
    for _ in range(rounds):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()[:12]
