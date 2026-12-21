from datetime import UTC, date, datetime

from main import (
    days_until,
    group_by_length,
    last_n,
    meeting_times,
    roll_dice,
    team_pairs,
)


def test_days_until():
    assert days_until(date(2027, 1, 20), date(2027, 1, 15)) == 5


def test_time_zones():
    times = meeting_times(
        datetime(2027, 1, 15, 9, 30, tzinfo=UTC), ["Asia/Kolkata", "America/New_York"]
    )
    assert times == {"Asia/Kolkata": "Fri 15:00", "America/New_York": "Fri 04:30"}


def test_seeded_dice_repeat():
    assert roll_dice(5, seed=1) == roll_dice(5, seed=1)
    assert all(1 <= d <= 6 for d in roll_dice(100, seed=2))


def test_collections_helpers():
    assert group_by_length(["ai", "ml", "code"]) == {2: ["ai", "ml"], 4: ["code"]}
    assert last_n(["a", "b", "c"], 2) == ["b", "c"]


def test_combinations():
    assert team_pairs(["A", "B", "C"]) == [("A", "B"), ("A", "C"), ("B", "C")]
