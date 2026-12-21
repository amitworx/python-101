"""Tests for the cart, in the order they were written (red → green → refactor)."""

from decimal import Decimal

import pytest
from cart import Cart, CartError, Coupon, Product, money

BOOK = Product("BK-101", "Python 101 book", money(499), gst_percent=0)
MOUSE = Product("MS-01", "Wireless mouse", money(799))
CABLE = Product("CB-02", "USB-C cable", money("149.50"))


@pytest.fixture
def cart():
    return Cart()


# Step 1: an empty cart
def test_new_cart_is_empty(cart):
    assert len(cart) == 0
    assert cart.subtotal == 0 and cart.total == 0


# Step 2: adding items
def test_add_one_item(cart):
    cart.add(BOOK)
    assert len(cart) == 1 and cart.subtotal == Decimal("499.00")


def test_adding_same_item_increases_quantity(cart):
    cart.add(MOUSE)
    cart.add(MOUSE, 2)
    assert cart.quantity("MS-01") == 3
    assert cart.subtotal == Decimal("2397.00")


@pytest.mark.parametrize("bad", [0, -1])
def test_quantity_must_be_positive(cart, bad):
    with pytest.raises(CartError):
        cart.add(BOOK, bad)


def test_max_quantity(cart):
    cart.add(CABLE, 10)
    with pytest.raises(CartError, match="at most 10"):
        cart.add(CABLE)


# Step 3: removing
def test_remove_some_then_all(cart):
    cart.add(CABLE, 3)
    cart.remove("CB-02", 1)
    assert cart.quantity("CB-02") == 2
    cart.remove("CB-02")
    assert len(cart) == 0


def test_remove_missing(cart):
    with pytest.raises(CartError, match="not in the cart"):
        cart.remove("NOPE")


# Step 4: money is exact
def test_subtotal_has_no_float_errors(cart):
    cart.add(CABLE, 3)
    assert cart.subtotal == Decimal("448.50")


# Step 5: GST per product
def test_gst_only_on_taxable_items(cart):
    cart.add(BOOK)  # books: 0% GST
    cart.add(MOUSE)  # 18%
    assert cart.gst == Decimal("143.82")
    assert cart.total == Decimal("1441.82")


# Step 6: coupons
def test_percent_coupon(cart):
    cart.add(MOUSE, 2)
    cart.apply_coupon(Coupon("TEN", percent_off=10))
    assert cart.discount == Decimal("159.80")
    assert cart.gst == Decimal("258.88")  # 18% of the discounted price


def test_flat_coupon_never_goes_below_zero(cart):
    cart.add(CABLE)
    cart.apply_coupon(Coupon("BIG", flat_off=money(500)))
    assert cart.discount == cart.subtotal
    assert cart.total == 0


def test_coupon_minimum(cart):
    cart.add(BOOK)
    with pytest.raises(CartError, match="at least 1000"):
        cart.apply_coupon(Coupon("WELCOME10", percent_off=10, min_subtotal=money(1000)))
    assert cart.coupon is None


# Step 7: the receipt
def test_receipt(cart):
    cart.add(BOOK)
    cart.add(MOUSE, 2)
    cart.apply_coupon(Coupon("WELCOME10", percent_off=10, min_subtotal=money(1000)))
    lines = cart.receipt().splitlines()
    assert lines[0] == "1 x Python 101 book     499.00"
    assert lines[-1] == "TOTAL                  2146.18"
