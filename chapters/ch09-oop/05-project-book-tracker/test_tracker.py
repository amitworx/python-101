from datetime import date, timedelta

import pytest
from tracker import Book, Library, LibraryError, Loan, Member, demo

DAY = date(2027, 1, 1)


@pytest.fixture
def lib():
    library = Library("Test")
    for i in range(5):
        library.add_book(Book(f"B{i}", f"Title {i}", "Author"))
    library.join(Member("M1", "Asha"))
    return library


def test_borrow_and_return_on_time(lib):
    loan = lib.borrow("B0", "M1", DAY)
    assert loan.due == DAY + timedelta(days=14)
    assert not lib.is_available("B0")
    assert lib.give_back("B0", DAY + timedelta(days=14)) == 0
    assert lib.is_available("B0")


def test_late_return_fine(lib):
    lib.borrow("B0", "M1", DAY)
    assert lib.give_back("B0", DAY + timedelta(days=17)) == 15


def test_rules(lib):
    lib.borrow("B0", "M1", DAY)
    with pytest.raises(LibraryError, match="already on loan"):
        lib.borrow("B0", "M1", DAY)
    lib.borrow("B1", "M1", DAY)
    lib.borrow("B2", "M1", DAY)
    with pytest.raises(LibraryError, match="already has 3"):
        lib.borrow("B3", "M1", DAY)
    with pytest.raises(LibraryError, match="unknown member"):
        lib.borrow("B4", "M9", DAY)
    with pytest.raises(LibraryError, match="duplicate"):
        lib.add_book(Book("B0", "x", "y"))
    with pytest.raises(LibraryError, match="not on loan"):
        lib.give_back("B4", DAY)


def test_overdue_sorted_by_due_date(lib):
    lib.borrow("B1", "M1", DAY + timedelta(days=2))
    lib.borrow("B0", "M1", DAY)
    late = lib.overdue(DAY + timedelta(days=30))
    assert [loan.book.isbn for loan in late] == ["B0", "B1"]


def test_container_behaviour_and_search(lib):
    assert len(lib) == 5 and "B3" in lib and "X" not in lib
    assert [b.isbn for b in lib.search("title 2")] == ["B2"]


def test_loan_fine_uses_returned_date():
    loan = Loan(Book("1", "t", "a"), Member("m", "n"), DAY)
    loan.returned = DAY + timedelta(days=15)
    assert loan.fine(on=DAY + timedelta(days=100)) == 5


def test_demo_report():
    report = demo().report(date(2027, 1, 20)).splitlines()
    assert report[0] == "Jaipur Community Library: 4 books, 2 members"
    assert "LATE 5d, fine ₹25" in report[3]
