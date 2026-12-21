import math
from datetime import date

import pytest
from ex1_rectangle import Rectangle
from ex2_savings import BankAccount, SavingsAccount
from ex3_shapes import Circle, Shape, Triangle, total_area
from ex4_vector import Vector
from ex5_reservations import ReservingLibrary, tracker


def test_rectangle():
    r = Rectangle(3, 4)
    assert r.area == 12 and not r.is_square
    assert Rectangle.square(5).is_square
    with pytest.raises(ValueError):
        r.width = 0


def test_savings():
    s = SavingsAccount("Asha", 12000, rate_percent=6)
    assert isinstance(s, BankAccount)
    assert s.add_monthly_interest() == 60.0
    assert s.balance == 12060.0 and s.history == ["+60.00"]


def test_shapes():
    shapes = [Circle(1), Triangle(4, 3)]
    assert total_area(shapes) == pytest.approx(math.pi + 6)
    assert shapes[1].describe() == "Triangle with area 6.00"
    with pytest.raises(TypeError):
        Shape()


def test_vector():
    a, b = Vector(1, 2), Vector(3, 4)
    assert a + b == Vector(4, 6)
    assert b - a == Vector(2, 2)
    assert 2 * a == a * 2 == Vector(2, 4)
    assert abs(Vector(3, 4)) == 5


def test_reservations():
    lib = ReservingLibrary("x")
    lib.add_book(tracker.Book("B", "T", "A"))
    for m in ("M1", "M2", "M3"):
        lib.join(tracker.Member(m, m))
    day = date(2027, 1, 1)
    lib.borrow("B", "M1", day)
    assert lib.reserve("B", "M2") == 1
    assert lib.reserve("B", "M3") == 2
    lib.give_back("B", day)
    with pytest.raises(tracker.LibraryError, match="reserved for M2"):
        lib.borrow("B", "M3", day)
    lib.borrow("B", "M2", day)
