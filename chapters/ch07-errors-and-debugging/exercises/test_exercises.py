import logging

import pytest
from ex1_sum_file import sum_file
from ex2_library import AlreadyBorrowed, BookNotFound, LibraryError, borrow
from ex3_retry import retry
from ex4_log_file import make_logger
from ex5_pin_code import clean_pin_code, validator


def test_sum_file(tmp_path):
    p = tmp_path / "n.txt"
    p.write_text("10\n# comment\n2.5\nabc\n\n-1\n", encoding="utf-8")
    assert sum_file(p) == (11.5, ["line 4: 'abc' is not a number"])


def test_library():
    loans = {"Gita": None, "Python 101": "Ravi"}
    borrow(loans, "Gita", "Amit")
    assert loans["Gita"] == "Amit"
    with pytest.raises(AlreadyBorrowed, match="already borrowed by Ravi"):
        borrow(loans, "Python 101", "Asha")
    with pytest.raises(BookNotFound):
        borrow(loans, "Missing", "Asha")
    assert issubclass(BookNotFound, LibraryError)


def test_retry_succeeds_on_third_try():
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("try again")
        return "ok"

    assert retry(flaky, attempts=3) == "ok"


def test_retry_gives_up():
    def always_fails():
        raise TimeoutError("slow")

    with pytest.raises(TimeoutError):
        retry(always_fails, attempts=2)


def test_log_file(tmp_path):
    log = tmp_path / "app.log"
    logger = make_logger("ex4", log)
    logger.debug("details")
    logger.warning("careful")
    for handler in logger.handlers:
        handler.close()
    assert log.read_text(encoding="utf-8") == "DEBUG:details\nWARNING:careful\n"
    assert logging.getLogger("ex4").level == logging.DEBUG


def test_pin_code():
    assert clean_pin_code("302 001") == "302001"
    for bad in ["02001", "012345", "30200A"]:
        with pytest.raises(validator.ValidationError):
            clean_pin_code(bad)
