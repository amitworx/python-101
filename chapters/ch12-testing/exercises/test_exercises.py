from datetime import date
from decimal import Decimal
from unittest.mock import Mock, call

import pytest
from ex1_slugify import slugify
from ex2_roman import from_roman, to_roman
from ex3_gradebook import Gradebook
from ex4_reminders import send_reminders
from ex5_bundle_offer import OfferCart, cart_project


# Exercise 1
@pytest.mark.parametrize(
    ("title", "slug"),
    [
        ("Hello World", "hello-world"),
        ("Python 101: Café Edition!", "python-101-cafe-edition"),
        ("  --Already-slugged--  ", "already-slugged"),
        ("C++ & C#", "c-c"),
        ("", ""),
    ],
)
def test_slugify(title, slug):
    assert slugify(title) == slug


def test_slugify_cuts_at_a_word_boundary():
    assert slugify("one two three four", max_length=10) == "one-two"


# Exercise 2
@pytest.mark.parametrize(
    ("number", "roman"),
    [
        (1, "I"),
        (4, "IV"),
        (9, "IX"),
        (14, "XIV"),
        (40, "XL"),
        (90, "XC"),
        (400, "CD"),
        (2026, "MMXXVI"),
        (3999, "MMMCMXCIX"),
    ],
)
def test_roman_both_ways(number, roman):
    assert to_roman(number) == roman
    assert from_roman(roman) == number


@pytest.mark.parametrize("bad", [0, 4000, -5])
def test_roman_range(bad):
    with pytest.raises(ValueError):
        to_roman(bad)


@pytest.mark.parametrize("bad", ["IIII", "ABC", "VX"])
def test_invalid_roman(bad):
    with pytest.raises(ValueError):
        from_roman(bad)


def test_round_trip_all():
    assert all(from_roman(to_roman(n)) == n for n in range(1, 4000))


# Exercise 3
@pytest.fixture
def book(tmp_path):
    gb = Gradebook(tmp_path / "grades.csv")
    gb.record("Asha", 90)
    gb.record("Asha", 75)
    gb.record("Ravi", 88)
    return gb


def test_average_and_top(book):
    assert book.average("Asha") == 82.5
    assert book.top() == "Ravi"


def test_score_range(book):
    with pytest.raises(ValueError):
        book.record("Asha", 101)


def test_gradebook_round_trip(book):
    book.save()
    assert Gradebook(book.path).scores == {"Asha": [90, 75], "Ravi": [88]}


# Exercise 4
def test_reminders():
    today = date(2027, 3, 9)
    tasks = [
        {"owner": "a@x.com", "title": "Tax return", "due": date(2027, 3, 10)},
        {
            "owner": "b@x.com",
            "title": "Done already",
            "due": date(2027, 3, 10),
            "done": True,
        },
        {"owner": "c@x.com", "title": "Later", "due": date(2027, 3, 20)},
    ]
    send = Mock()
    assert send_reminders(tasks, send, today) == 1
    assert send.call_args_list == [
        call(
            "a@x.com", "Due tomorrow: Tax return", "Hi! 'Tax return' is due on 10 Mar."
        )
    ]


def test_reminder_failure_propagates():
    send = Mock(side_effect=ConnectionError)
    with pytest.raises(ConnectionError):
        send_reminders(
            [{"owner": "a", "title": "t", "due": date(2027, 1, 2)}],
            send,
            date(2027, 1, 1),
        )


# Exercise 5
SOCKS = cart_project.Product("SK-1", "Socks", Decimal("100.00"), gst_percent=0)


@pytest.mark.parametrize(
    ("quantity", "subtotal"),
    [(2, "200.00"), (3, "200.00"), (5, "400.00"), (6, "400.00")],
)
def test_three_for_two(quantity, subtotal):
    cart = OfferCart(three_for_two={"SK-1"})
    cart.add(SOCKS, quantity)
    assert cart.subtotal == Decimal(subtotal)


def test_offer_only_on_listed_products():
    cart = OfferCart()
    cart.add(SOCKS, 3)
    assert cart.subtotal == Decimal("300.00")
