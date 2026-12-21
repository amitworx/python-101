"""Exercise 1: find near-duplicate questions in an FAQ by comparing every pair of vectors."""

from collections.abc import Sequence

import numpy as np


def near_duplicates(
    vectors: np.ndarray, texts: Sequence[str], threshold: float = 0.8
) -> list[tuple[str, str, float]]:
    """Pairs whose cosine similarity is at least `threshold`, most similar first.
    Rows of `vectors` must have length 1."""
    scores = vectors @ vectors.T
    i, j = np.triu_indices(len(texts), k=1)  # each pair once, never a text with itself
    keep = scores[i, j] >= threshold
    pairs = [
        (texts[a], texts[b], float(scores[a, b]))
        for a, b in zip(i[keep], j[keep], strict=True)
    ]
    return sorted(pairs, key=lambda p: p[2], reverse=True)
