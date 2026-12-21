"""Exercise 4: never pay twice for the same embedding: a cache that wraps any embedder."""

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np


class CachedEmbedder:
    def __init__(self, inner: Any, path: Path) -> None:
        self.inner, self.path = inner, path
        self.dimensions = inner.dimensions
        self.cache: dict[str, list[float]] = (
            json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        )
        self.misses = 0

    def key(self, text: str, kind: str) -> str:
        # the embedder's name is part of the key: vectors from different models don't mix
        return hashlib.sha256(
            f"{type(self.inner).__name__}|{kind}|{text}".encode()
        ).hexdigest()

    def embed(self, texts: Sequence[str], kind: str = "document") -> np.ndarray:
        keys = [self.key(t, kind) for t in texts]
        missing = list(
            dict.fromkeys(
                t for t, k in zip(texts, keys, strict=True) if k not in self.cache
            )
        )
        if missing:
            self.misses += len(missing)
            for text, vector in zip(
                missing, self.inner.embed(missing, kind), strict=True
            ):
                self.cache[self.key(text, kind)] = vector.tolist()
            self.path.write_text(json.dumps(self.cache), encoding="utf-8")
        return np.array([self.cache[k] for k in keys])
