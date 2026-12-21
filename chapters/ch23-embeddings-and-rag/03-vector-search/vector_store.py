"""Chapter 23.3: vector search: find the chunks whose meaning is closest to a question.

Run it:
    uv run chapters/ch23-embeddings-and-rag/03-vector-search/vector_store.py
"""

import json
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# Reuse the code from 23.1 and 23.2, which live in neighbouring folders
sys.path[:0] = [str(HERE.parent / "01-embeddings"), str(HERE.parent / "02-chunking")]
from chunking import HANDBOOK, Chunk, load_folder  # noqa: E402
from embedders import Embedder, HashingEmbedder  # noqa: E402


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class VectorStore:
    """Chunks and their vectors, kept side by side: row i of `vectors` belongs to chunks[i]."""

    def __init__(self, embedder: Embedder) -> None:
        self.embedder = embedder
        self.chunks: list[Chunk] = []
        self.vectors = np.empty((0, embedder.dimensions))

    def __len__(self) -> int:
        return len(self.chunks)

    def add(self, chunks: list[Chunk]) -> None:
        if not chunks:
            return
        new = self.embedder.embed([c.for_embedding for c in chunks], kind="document")
        self.vectors = np.vstack([self.vectors, new])
        self.chunks += chunks

    def search(
        self,
        query: str,
        k: int = 3,
        *,
        min_score: float = 0.0,
        where: Callable[[Chunk], bool] | None = None,
    ) -> list[Hit]:
        if not self.chunks:
            return []
        q = self.embedder.embed([query], kind="query")[0]
        scores = self.vectors @ q  # one cosine similarity per chunk, all at once
        if where is not None:  # filter on metadata, such as the source file
            allowed = np.array([where(c) for c in self.chunks])
            scores = np.where(allowed, scores, -np.inf)
        best = np.argsort(scores)[::-1][:k]  # highest first
        return [
            Hit(self.chunks[i], float(scores[i]))
            for i in best
            if scores[i] >= min_score
        ]

    def save(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "vectors.npy", self.vectors)
        meta = {
            "embedder": type(self.embedder).__name__,
            "dimensions": self.embedder.dimensions,
            "chunks": [asdict(c) for c in self.chunks],
        }
        (folder / "index.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
        )

    @classmethod
    def load(cls, folder: Path, embedder: Embedder) -> VectorStore:
        meta = json.loads((folder / "index.json").read_text(encoding="utf-8"))
        if (meta["embedder"], meta["dimensions"]) != (
            type(embedder).__name__,
            embedder.dimensions,
        ):
            # vectors from different models live in different spaces: never mix them
            raise ValueError(
                f"Index was built with {meta['embedder']} ({meta['dimensions']} dimensions)"
            )
        store = cls(embedder)
        store.chunks = [Chunk(**c) for c in meta["chunks"]]
        store.vectors = np.load(folder / "vectors.npy")
        return store


QUESTIONS = [
    "How do I get a refund?",
    "What laptop do I need?",
    "When is the centre closed?",
    "What happens if I am late?",
]


def main() -> None:
    store = VectorStore(HashingEmbedder())
    store.add(load_folder(HANDBOOK, max_chars=300))
    print(f"{len(store)} chunks, vectors {store.vectors.shape}\n")
    for question in QUESTIONS:
        print(question)
        for hit in store.search(question, k=2):
            print(f"  {hit.score:.2f}  [{hit.chunk.heading}] {hit.chunk.text[:60]}...")

    rng = np.random.default_rng(0)
    many = rng.standard_normal((100_000, 1024)).astype(np.float32)
    query = rng.standard_normal(1024).astype(np.float32)
    start = time.perf_counter()
    top = np.argsort(many @ query)[::-1][:5]
    elapsed = time.perf_counter() - start
    print(
        f"\nBrute force over 100,000 vectors of 1,024 dimensions: {elapsed * 1000:.0f} ms (top row {top[0]})"
    )


if __name__ == "__main__":
    main()
