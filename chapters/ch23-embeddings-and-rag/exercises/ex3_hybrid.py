"""Exercise 3: hybrid search: combine keyword and vector rankings with reciprocal rank fusion."""

from collections import defaultdict
from collections.abc import Hashable, Sequence


def reciprocal_rank_fusion[T: Hashable](
    rankings: Sequence[Sequence[T]], k: int = 60
) -> list[T]:
    """Each list votes 1 / (k + rank) for each item. Ranks, not raw scores, so lists whose
    scores are on different scales (BM25 and cosine) can be combined fairly."""
    votes: defaultdict[T, float] = defaultdict(float)
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            votes[item] += 1 / (k + rank)
    return sorted(votes, key=lambda item: votes[item], reverse=True)
