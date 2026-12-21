import pytest
from main import Money, Playlist


def test_money_text():
    assert repr(Money(1499)) == "Money(1499, 'INR')"
    assert str(Money(1234.5)) == "₹1,234.50"
    assert str(Money(3, "USD")) == "$3.00"


def test_money_maths_and_ordering():
    assert Money(10) + Money(5) == Money(15)
    assert 3 * Money(10) == Money(10) * 3 == Money(30)
    assert Money(1) < Money(2) and Money(2) >= Money(2)
    assert max([Money(3), Money(9), Money(1)]) == Money(9)
    assert sum([Money(1), Money(2)], Money(0)) == Money(3)


def test_money_rules():
    with pytest.raises(ValueError):
        Money(1) + Money(1, "USD")
    with pytest.raises(TypeError):
        Money(1) + 5
    assert not Money(0)
    assert len({Money(1), Money(1.0)}) == 1


def test_playlist_acts_like_a_sequence():
    p = Playlist("x", ["A", "b"])
    assert len(p) == 2 and p[1] == "b" and list(p) == ["A", "b"]
    assert "a" in p and "c" not in p
    assert repr(p) == "Playlist('x', 2 songs)"
