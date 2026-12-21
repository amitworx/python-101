"""Exercise 7.2: a small exception hierarchy for a library."""


class LibraryError(Exception):
    pass


class BookNotFound(LibraryError):
    def __init__(self, title: str) -> None:
        self.title = title
        super().__init__(f"no book called {title!r}")


class AlreadyBorrowed(LibraryError):
    def __init__(self, title: str, borrower: str) -> None:
        self.title, self.borrower = title, borrower
        super().__init__(f"{title!r} is already borrowed by {borrower}")


def borrow(loans: dict[str, str | None], title: str, who: str) -> None:
    if title not in loans:
        raise BookNotFound(title)
    if (current := loans[title]) is not None:
        raise AlreadyBorrowed(title, current)
    loans[title] = who
