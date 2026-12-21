import main
from main import (
    PointDict,
    PointSlots,
    grid_paths,
    grid_paths_plain,
    memory_of,
    merge_by_time,
    shipping_quote,
    top_k,
)


def test_grid_paths_by_hand() -> None:
    # 2x2 grid: right-down or down-right; 3x3: choose 2 of 4 moves = 6
    assert grid_paths(2, 2) == grid_paths_plain(2, 2) == 2
    assert grid_paths(3, 3) == grid_paths_plain(3, 3) == 6


def test_cache_avoids_repeated_work() -> None:
    main.calls = 0
    grid_paths_plain(10, 10)
    plain_calls = main.calls
    grid_paths.cache_clear()
    grid_paths(10, 10)
    # each (rows, cols) pair is computed once: 10 x 10 pairs, minus (1, 1), which is never reached
    assert grid_paths.cache_info().misses == 99
    assert plain_calls > 90_000


def test_lru_cache_hits() -> None:
    shipping_quote.cache_clear()
    for pin in ["302001", "302001", "400001", "302001"]:
        shipping_quote(pin, 2)
    info = shipping_quote.cache_info()
    assert (info.hits, info.misses) == (2, 2)
    assert shipping_quote("302001", 2) == 40 + 15 + 24


def test_top_k() -> None:
    scores = {"Asha": 91, "Ravi": 78, "Meera": 88, "Kabir": 95}
    assert top_k(scores, 2) == [("Kabir", 95), ("Asha", 91)]


def test_merge() -> None:
    assert [
        t
        for t, _ in merge_by_time(
            [(1, "a"), (5, "e")], [(2, "b"), (3, "c")], [(4, "d")]
        )
    ] == [1, 2, 3, 4, 5]


def test_slots_use_less_memory() -> None:
    assert memory_of(PointSlots, 10_000) < memory_of(PointDict, 10_000)
