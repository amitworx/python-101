from main import (
    find_emails,
    find_pin_codes,
    parse_invoice,
    split_sentences,
    to_iso_dates,
)


def test_pin_codes_ignore_longer_numbers():
    assert find_pin_codes("302001 and 9876543210 and 110001.") == ["302001", "110001"]


def test_emails():
    assert find_emails("a.b+c@x.co.in, bad@, ok@y.com") == ["a.b+c@x.co.in", "ok@y.com"]


def test_iso_dates():
    assert to_iso_dates("on 5/7/2026 and 25/12/2026") == "on 2026-07-05 and 2026-12-25"


def test_invoice():
    assert parse_invoice("INV-2027-042") == (2027, 42)
    assert parse_invoice("xINV-2027-042") is None
    assert parse_invoice("INV-2027-0421") is None


def test_split_sentences():
    assert split_sentences("A. B? C!") == ["A.", "B?", "C!"]
