"""Exercise 12.5 (TDD): add a 'buy 2, get 1 free' offer to the cart."""

import importlib.util
from decimal import Decimal
from pathlib import Path

_path = Path(__file__).parents[1] / "06-project-shopping-cart-tdd" / "cart.py"
_spec = importlib.util.spec_from_file_location("cart_project", _path)
cart_project = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cart_project)


class OfferCart(cart_project.Cart):
    def __init__(self, three_for_two: set[str] | None = None) -> None:
        super().__init__()
        self.three_for_two = three_for_two or set()

    @property
    def offer_discount(self) -> Decimal:
        total = Decimal("0")
        for sku, (product, quantity) in self._lines.items():
            if sku in self.three_for_two:
                total += product.price * (quantity // 3)
        return cart_project.money(total)

    @property
    def subtotal(self) -> Decimal:
        return super().subtotal - self.offer_discount
