import pytest
from main import (
    Counter,
    binary_search,
    growth_table,
    has_duplicates_pairs,
    has_duplicates_set,
    linear_search,
    steps,
)


@pytest.mark.parametrize("search", [linear_search, binary_search])
def test_searches_find_items(search) -> None:  # type: ignore[no-untyped-def]
    items = [2, 3, 5, 7, 11, 13]
    assert search(items, 7, Counter()) == 3
    assert search(items, 2, Counter()) == 0
    assert search(items, 4, Counter()) == -1
    assert search([], 1, Counter()) == -1


def test_duplicates() -> None:
    for func in (has_duplicates_pairs, has_duplicates_set):
        assert func([1, 2, 3, 2], Counter()) is True
        assert func([1, 2, 3], Counter()) is False


def test_step_counts_by_hand() -> None:
    items = list(range(8))
    assert steps(linear_search, items, -1) == 8  # looks at every item
    assert (
        steps(binary_search, items, -1) == 4
    )  # range of 8 -> 4 -> 2 -> 1 -> 0: log2(8) + 1
    assert steps(has_duplicates_pairs, items) == 28  # 8 x 7 / 2 pairs
    assert steps(has_duplicates_set, items) == 8


def test_growth_rates() -> None:
    (n1, lin1, bin1, pairs1, set1), (n2, lin2, bin2, pairs2, set2) = growth_table(
        [1_000, 2_000]
    )
    assert lin2 == 2 * lin1  # O(n): double n, double the work
    assert set2 == 2 * set1
    assert bin2 == bin1 + 1  # O(log n): double n, one more step
    assert pairs2 / pairs1 == pytest.approx(
        4, rel=0.01
    )  # O(n²): double n, four times the work
