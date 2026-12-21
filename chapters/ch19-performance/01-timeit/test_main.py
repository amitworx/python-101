from main import (
    best_of,
    join_method,
    join_plus,
    report,
    squares_comprehension,
    squares_loop,
    squares_map,
)


def test_all_versions_agree() -> None:
    assert squares_loop(100) == squares_comprehension(100) == squares_map(100)
    words = ["a", "b", "c"]
    assert join_plus(words) == join_method(words) == "a b c "


def test_best_of_returns_seconds_per_call() -> None:
    seconds = best_of(lambda: sum(range(1000)), repeat=3, number=10)
    assert 0 < seconds < 0.1


def test_report_picks_units() -> None:
    assert report("x", 0.0025).endswith("2.50 ms")
    assert report("x", 0.0000025).endswith("2.5 µs")
    assert report("x", 0.000000025).endswith("25.0 ns")


def test_set_lookup_is_faster_than_list() -> None:
    data = list(range(50_000))
    as_set = set(data)
    assert best_of(lambda: 49_999 in as_set, number=200) < best_of(
        lambda: 49_999 in data, number=200
    )
