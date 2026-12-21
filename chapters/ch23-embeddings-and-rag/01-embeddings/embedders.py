"""Embedders turn text into vectors: texts with similar content get vectors pointing the same way.

Three interchangeable embedders share one Protocol:
- HashingEmbedder: built from scratch with NumPy. Free, offline, instant; matches words, not meaning.
- VoyageEmbedder: Voyage AI's API (the embedding provider Anthropic recommends), over plain HTTP.
- LocalModelEmbedder: a sentence-transformers model on your own CPU (optional install).
"""

import hashlib
import math
import re
from collections import Counter
from collections.abc import Sequence
from typing import Literal, Protocol

import httpx
import numpy as np

Kind = Literal["document", "query"]
Vectors = np.ndarray  # shape (number of texts, dimensions), each row of length 1


class Embedder(Protocol):
    dimensions: int

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> Vectors: ...


def normalise(vectors: Vectors) -> Vectors:
    """Scale every row to length 1, so a dot product is the cosine similarity."""
    lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(lengths == 0, 1, lengths)


def cosine(a: Vectors, b: Vectors) -> float:
    """cos(angle) between two vectors: 1 = same direction, 0 = unrelated."""
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


_COMMON = """a an and are as at be by can do for from has have how i if in is it its my of on or
our the their there this to was we what when where which who will with you your"""
STOP_WORDS = set(_COMMON.split())  # words too common to say anything about the topic


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS]


class HashingEmbedder:
    """Counts words and 3-letter pieces of words, hashed into a fixed number of slots.

    'refund' and 'refunds' share most pieces, so they land close together. But 'cheap' and
    'inexpensive' share nothing: this embedder sees spelling, not meaning.
    """

    def __init__(self, dimensions: int = 1024) -> None:
        self.dimensions = dimensions

    def _slot(self, feature: str) -> int:
        # hashlib, not hash(): Python's hash() of a string changes every run
        digest = hashlib.blake2b(feature.encode(), digest_size=8).digest()
        return int.from_bytes(digest) % self.dimensions

    def features(self, text: str) -> Counter[str]:
        found: Counter[str] = Counter()
        for word in words(text):
            found[f"w:{word}"] += 1
            padded = f"<{word}>"
            found.update(f"c:{padded[i : i + 3]}" for i in range(len(padded) - 2))
        return found

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> Vectors:
        vectors = np.zeros((len(texts), self.dimensions))
        for row, text in enumerate(texts):
            for feature, count in self.features(text).items():
                # whole words count double
                weight = 2.0 if feature.startswith("w:") else 1.0
                vectors[row, self._slot(feature)] += weight * (1 + math.log(count))
        return normalise(vectors)


class VoyageEmbedder:
    """Voyage AI's embeddings API. Queries and documents are embedded slightly differently."""

    URL = "https://api.voyageai.com/v1/embeddings"

    def __init__(
        self,
        api_key: str,
        model: str = "voyage-4",
        dimensions: int = 1024,
        client: httpx.Client | None = None,
    ) -> None:
        self.model, self.dimensions = model, dimensions
        self.client = client or httpx.Client(timeout=60)
        self.headers = {"Authorization": f"Bearer {api_key}"}
        self.tokens_used = 0

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> Vectors:
        rows: list[list[float]] = []
        # the API accepts a list of texts per request; send them in batches of 128
        for start in range(0, len(texts), 128):
            body = {
                "input": list(texts[start : start + 128]),
                "model": self.model,
                "input_type": kind,
                "output_dimension": self.dimensions,
            }
            response = self.client.post(self.URL, json=body, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            self.tokens_used += data["usage"]["total_tokens"]
            rows += [
                item["embedding"]
                for item in sorted(data["data"], key=lambda d: d["index"])
            ]
        return normalise(np.array(rows))


class LocalModelEmbedder:
    """A small open model on your own CPU: `uv add sentence-transformers` (it also installs PyTorch).

    The first run downloads the model (about 90 MB) from Hugging Face.
    """

    def __init__(self, model: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        from sentence_transformers import SentenceTransformer  # imported only when used

        self.model = SentenceTransformer(model)
        self.dimensions = self.model.get_sentence_embedding_dimension() or 0

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> Vectors:
        return normalise(np.asarray(self.model.encode(list(texts))))
