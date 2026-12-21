"""Chapter 9.5 mini project: a library book tracker built from classes.

Run the demo:
    uv run chapters/ch09-oop/05-project-book-tracker/tracker.py
"""

from datetime import date, timedelta


class LibraryError(Exception):
    pass


class Book:
    def __init__(self, isbn: str, title: str, author: str) -> None:
        self.isbn = isbn
        self.title = title
        self.author = author

    def __repr__(self) -> str:
        return f"Book({self.isbn!r}, {self.title!r})"

    def __str__(self) -> str:
        return f"{self.title} by {self.author}"


class Member:
    MAX_LOANS = 3

    def __init__(self, member_id: str, name: str) -> None:
        self.member_id = member_id
        self.name = name

    def __repr__(self) -> str:
        return f"Member({self.member_id!r}, {self.name!r})"


class Loan:
    LOAN_DAYS = 14
    FINE_PER_DAY = 5  # rupees

    def __init__(self, book: Book, member: Member, borrowed: date) -> None:
        self.book = book
        self.member = member
        self.borrowed = borrowed
        self.returned: date | None = None

    @property
    def due(self) -> date:
        return self.borrowed + timedelta(days=self.LOAN_DAYS)

    def days_late(self, on: date) -> int:
        end = self.returned or on
        return max(0, (end - self.due).days)

    def fine(self, on: date) -> int:
        return self.days_late(on) * self.FINE_PER_DAY

    @property
    def is_open(self) -> bool:
        return self.returned is None


class Library:
    """Keeps the catalogue, the members and every loan."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: list[Loan] = []

    # --- catalogue -------------------------------------------------------
    def add_book(self, book: Book) -> None:
        if book.isbn in self._books:
            raise LibraryError(f"duplicate ISBN {book.isbn}")
        self._books[book.isbn] = book

    def join(self, member: Member) -> None:
        self._members[member.member_id] = member

    def __len__(self) -> int:
        return len(self._books)

    def __contains__(self, isbn: str) -> bool:
        return isbn in self._books

    def search(self, text: str) -> list[Book]:
        text = text.casefold()
        return [
            b
            for b in self._books.values()
            if text in b.title.casefold() or text in b.author.casefold()
        ]

    # --- loans -----------------------------------------------------------
    def _open_loan_for(self, isbn: str) -> Loan | None:
        return next(
            (loan for loan in self._loans if loan.book.isbn == isbn and loan.is_open),
            None,
        )

    def loans_of(self, member_id: str) -> list[Loan]:
        return [
            loan
            for loan in self._loans
            if loan.member.member_id == member_id and loan.is_open
        ]

    def is_available(self, isbn: str) -> bool:
        return isbn in self._books and self._open_loan_for(isbn) is None

    def borrow(self, isbn: str, member_id: str, on: date) -> Loan:
        if isbn not in self._books:
            raise LibraryError(f"unknown ISBN {isbn}")
        member = self._members.get(member_id)
        if member is None:
            raise LibraryError(f"unknown member {member_id}")
        if not self.is_available(isbn):
            raise LibraryError(f"{self._books[isbn].title!r} is already on loan")
        if len(self.loans_of(member_id)) >= member.MAX_LOANS:
            raise LibraryError(f"{member.name} already has {member.MAX_LOANS} books")
        loan = Loan(self._books[isbn], member, on)
        self._loans.append(loan)
        return loan

    def give_back(self, isbn: str, on: date) -> int:
        """Return a book; gives the fine due (0 if on time)."""
        loan = self._open_loan_for(isbn)
        if loan is None:
            raise LibraryError(f"{isbn} is not on loan")
        loan.returned = on
        return loan.fine(on)

    def overdue(self, on: date) -> list[Loan]:
        return sorted(
            (loan for loan in self._loans if loan.is_open and loan.days_late(on) > 0),
            key=lambda loan: loan.due,
        )

    def report(self, on: date) -> str:
        lines = [f"{self.name}: {len(self)} books, {len(self._members)} members"]
        for book in sorted(self._books.values(), key=lambda b: b.title):
            loan = self._open_loan_for(book.isbn)
            status = (
                "available"
                if loan is None
                else f"with {loan.member.name}, due {loan.due:%d %b}"
            )
            if loan and loan.days_late(on):
                status += f" (LATE {loan.days_late(on)}d, fine ₹{loan.fine(on)})"
            lines.append(f"  {book.title:<28} {status}")
        return "\n".join(lines)


def demo() -> Library:
    lib = Library("Jaipur Community Library")
    for isbn, title, author in [
        ("978-0", "Python Crash Course", "Eric Matthes"),
        ("978-1", "Clean Code", "Robert C. Martin"),
        ("978-2", "The Pragmatic Programmer", "Hunt & Thomas"),
        ("978-3", "Fluent Python", "Luciano Ramalho"),
    ]:
        lib.add_book(Book(isbn, title, author))
    lib.join(Member("M1", "Asha"))
    lib.join(Member("M2", "Ravi"))
    start = date(2027, 1, 1)
    lib.borrow("978-0", "M1", start)
    lib.borrow("978-3", "M1", start + timedelta(days=10))
    lib.borrow("978-1", "M2", start + timedelta(days=3))
    return lib


if __name__ == "__main__":
    library = demo()
    today = date(2027, 1, 20)
    print(library.report(today))
    print("search 'python':", library.search("python"))
    print("Ravi returns Clean Code, fine:", library.give_back("978-1", today), "rupees")
    try:
        library.borrow("978-3", "M2", today)
    except LibraryError as error:
        print("LibraryError:", error)
