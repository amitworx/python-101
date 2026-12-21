"""Chapter 12.6 mini project: a shopping cart, built test first.

Every behaviour here started as a failing test in test_cart.py.

Run it:
    uv run chapters/ch12-testing/06-project-shopping-cart-tdd/cart.py
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

PAISE = Decimal("0.01")


def money(value: str | int | Decimal) -> Decimal:
    return Decimal(value).quantize(PAISE, rounding=ROUND_HALF_UP)


class CartError(Exception):
    pass


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: Decimal
    gst_percent: int = 18


@dataclass(frozen=True)
class Coupon:
    code: str
    percent_off: int = 0
    flat_off: Decimal = Decimal("0")
    min_subtotal: Decimal = Decimal("0")


class Cart:
    MAX_QUANTITY = 10

    def __init__(self) -> None:
        self._lines: dict[str, tuple[Product, int]] = {}
        self.coupon: Coupon | None = None

    def add(self, product: Product, quantity: int = 1) -> None:
        if quantity < 1:
            raise CartError("quantity must be at least 1")
        _, current = self._lines.get(product.sku, (product, 0))
        if current + quantity > self.MAX_QUANTITY:
            raise CartError(f"at most {self.MAX_QUANTITY} of {product.name}")
        self._lines[product.sku] = (product, current + quantity)

    def remove(self, sku: str, quantity: int | None = None) -> None:
        if sku not in self._lines:
            raise CartError(f"{sku} is not in the cart")
        product, current = self._lines[sku]
        if quantity is None or quantity >= current:
            del self._lines[sku]
        else:
            self._lines[sku] = (product, current - quantity)

    def quantity(self, sku: str) -> int:
        return self._lines.get(sku, (None, 0))[1]

    def __len__(self) -> int:
        return sum(q for _, q in self._lines.values())

    @property
    def subtotal(self) -> Decimal:
        return money(sum((p.price * q for p, q in self._lines.values()), Decimal("0")))

    def apply_coupon(self, coupon: Coupon) -> None:
        if self.subtotal < coupon.min_subtotal:
            raise CartError(
                f"{coupon.code} needs a subtotal of at least {coupon.min_subtotal}"
            )
        self.coupon = coupon

    @property
    def discount(self) -> Decimal:
        if self.coupon is None:
            return Decimal("0.00")
        off = self.subtotal * self.coupon.percent_off / 100 + self.coupon.flat_off
        return money(min(off, self.subtotal))

    @property
    def gst(self) -> Decimal:
        """GST on the discounted price, with the discount shared across lines by value."""
        if not self.subtotal:
            return Decimal("0.00")
        share = 1 - self.discount / self.subtotal
        return money(
            sum(
                (
                    p.price * q * share * p.gst_percent / 100
                    for p, q in self._lines.values()
                ),
                Decimal("0"),
            )
        )

    @property
    def total(self) -> Decimal:
        return self.subtotal - self.discount + self.gst

    def receipt(self) -> str:
        lines = [
            f"{q} x {p.name:<16} {money(p.price * q):>9}"
            for p, q in self._lines.values()
        ]
        lines += [
            f"{'Subtotal':<20} {self.subtotal:>9}",
            f"{'Discount':<20} {-self.discount:>9}",
            f"{'GST':<20} {self.gst:>9}",
            f"{'TOTAL':<20} {self.total:>9}",
        ]
        return "\n".join(lines)


def main() -> None:
    cart = Cart()
    cart.add(Product("BK-101", "Python 101 book", money(499), gst_percent=0))
    cart.add(Product("MS-01", "Wireless mouse", money(799)), 2)
    cart.apply_coupon(Coupon("WELCOME10", percent_off=10, min_subtotal=money(1000)))
    print(cart.receipt())


if __name__ == "__main__":
    main()
