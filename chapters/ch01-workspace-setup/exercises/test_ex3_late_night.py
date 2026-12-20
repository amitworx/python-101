import pytest
from ex3_late_night import part_of_day


# The original tests for hours 0 and 4 expected "night" and failed after the
# change. They now expect "late night"; 21 to 23 are still "night".
@pytest.mark.parametrize(
    ("hour", "expected"),
    [
        (0, "late night"),
        (4, "late night"),
        (5, "morning"),
        (21, "night"),
        (23, "night"),
    ],
)
def test_part_of_day(hour, expected):
    assert part_of_day(hour) == expected
