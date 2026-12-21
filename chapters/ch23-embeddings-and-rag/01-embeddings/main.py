"""Chapter 23.1: embeddings: turning text into vectors that can be compared.

Run it:
    uv run chapters/ch23-embeddings-and-rag/01-embeddings/main.py
"""

import os

import numpy as np
from embedders import Embedder, HashingEmbedder, VoyageEmbedder, cosine

SENTENCES = [
    "How do I get a refund?",
    "Refunds are paid within 10 working days.",
    "Can I get my money back if I cancel?",
    "The centre is closed on Sundays.",
    "Is the course cheap?",
    "The course is inexpensive.",
]


def similarity_table(embedder: Embedder, sentences: list[str]) -> str:
    vectors = embedder.embed(sentences)
    # all pairs at once: rows have length 1, so dot = cosine
    scores = vectors @ vectors.T
    lines = ["     " + " ".join(f"{i:>5}" for i in range(len(sentences)))]
    for i, row in enumerate(scores):
        lines.append(f"{i:>3}  " + " ".join(f"{s:5.2f}" for s in row))
    return "\n".join(lines)


def main() -> None:
    print("Cosine similarity by hand, in two dimensions:")
    for b in ([2.0, 2.0], [1.0, 0.0], [0.0, 3.0], [-1.0, -1.0]):
        print(f"  [1, 1] vs {b}: {cosine(np.array([1.0, 1.0]), np.array(b)):+.2f}")

    embedder = HashingEmbedder()
    print(f"\nHashingEmbedder: {embedder.dimensions} dimensions")
    for i, sentence in enumerate(SENTENCES):
        print(f"{i:>3}  {sentence}")
    print(similarity_table(embedder, SENTENCES))

    if key := os.environ.get("VOYAGE_API_KEY"):
        print("\nVoyage AI (voyage-4):")
        print(similarity_table(VoyageEmbedder(key), SENTENCES))


if __name__ == "__main__":
    main()
