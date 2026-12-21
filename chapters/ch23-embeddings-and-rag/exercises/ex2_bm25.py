"""Exercise 2: BM25, the classic keyword ranking used by search engines for decades."""

import math
import re
from collections import Counter


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = [Counter(tokens(d)) for d in documents]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average = sum(self.lengths) / len(self.docs)
        self.k1, self.b = k1, b
        containing = Counter(word for doc in self.docs for word in doc)
        n = len(self.docs)
        # rare words are worth more than common ones
        self.idf = {
            w: math.log(1 + (n - df + 0.5) / (df + 0.5)) for w, df in containing.items()
        }

    def score(self, query: str, index: int) -> float:
        doc, length = self.docs[index], self.lengths[index]
        total = 0.0
        for word in tokens(query):
            tf = doc[word]
            if tf:
                # repeats help, with diminishing returns; long documents are penalised a little
                norm = tf + self.k1 * (1 - self.b + self.b * length / self.average)
                total += self.idf[word] * tf * (self.k1 + 1) / norm
        return total

    def search(self, query: str, k: int = 3) -> list[tuple[int, float]]:
        scored = [(i, self.score(query, i)) for i in range(len(self.docs))]
        return sorted(
            [s for s in scored if s[1] > 0], key=lambda s: s[1], reverse=True
        )[:k]
