import pytest
from main import can_vote, describe_score, display_name


@pytest.mark.parametrize(
    ("age", "citizen", "expected"),
    [(18, True, True), (17, True, False), (30, False, False)],
)
def test_can_vote(age, citizen, expected):
    assert can_vote(age, citizen) is expected


def test_none_is_not_zero():
    assert describe_score(None) == "not attempted"
    assert describe_score(0) == "attempted, scored zero"
    assert describe_score(55) == "scored 55"


def test_display_name_fallback():
    assert display_name("") == "Anonymous"
    assert display_name("Amit") == "Amit"


def test_falsy_values():
    assert not any([0, 0.0, "", [], {}, None, False])
