from pathlib import Path

import numpy as np
import pytest

# vector_store puts the 23.1 and 23.2 folders on the import path, so import through it
from vector_store import HANDBOOK, Chunk, HashingEmbedder, VectorStore, load_folder


class AxisEmbedder:
    """A fake embedder with obvious answers: each keyword is its own direction."""

    dimensions = 3
    AXES = ("fees", "laptop", "holiday")

    def embed(self, texts, kind="document"):  # type: ignore[no-untyped-def]
        rows = [[float(axis in t.lower()) for axis in self.AXES] for t in texts]
        v = np.array(rows) + 1e-9
        return v / np.linalg.norm(v, axis=1, keepdims=True)


CHUNKS = [
    Chunk("a.md", "", "Fees are due monthly."),
    Chunk("b.md", "", "Bring a laptop."),
    Chunk("b.md", "", "Holiday on Sunday."),
]


def store() -> VectorStore:
    s = VectorStore(AxisEmbedder())
    s.add(CHUNKS)
    return s


def test_search_ranks_by_cosine() -> None:
    hits = store().search("which laptop?", k=2)
    assert hits[0].chunk.text == "Bring a laptop."
    assert hits[0].score == pytest.approx(1)


def test_min_score_and_where_filter() -> None:
    assert len(store().search("laptop", k=3, min_score=0.5)) == 1
    hits = store().search("laptop", k=3, where=lambda c: c.source == "a.md")
    assert [h.chunk.source for h in hits] == ["a.md"]


def test_empty_store() -> None:
    assert VectorStore(AxisEmbedder()).search("x") == []


def test_save_and_load_round_trip(tmp_path: Path) -> None:
    s = store()
    s.save(tmp_path)
    loaded = VectorStore.load(tmp_path, AxisEmbedder())
    assert loaded.chunks == s.chunks and np.array_equal(loaded.vectors, s.vectors)


def test_load_refuses_a_different_embedder(tmp_path: Path) -> None:
    store().save(tmp_path)
    with pytest.raises(ValueError, match="AxisEmbedder"):
        VectorStore.load(tmp_path, HashingEmbedder())


def test_handbook_questions_find_the_right_section() -> None:
    s = VectorStore(HashingEmbedder())
    s.add(load_folder(HANDBOOK, max_chars=300))
    assert s.search("How do I get a refund?")[0].chunk.heading.endswith("Refunds")
    assert s.search("When is the centre closed?")[0].chunk.heading.endswith("Holidays")
