"""The shape of an invoice, and the business rules that the numbers must follow."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

PAISA = Decimal("0.01")
GSTIN = r"^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]$"  # India's 15-character GST number


class LineItem(BaseModel):
    description: str
    quantity: Decimal = Field(gt=0)
    unit_price: Decimal = Field(ge=0, description="Price of one unit, before tax")
    amount: Decimal = Field(description="The line total as printed on the invoice")


class Invoice(BaseModel):
    vendor: str = Field(description="The business that issued the invoice")
    vendor_gstin: str | None = Field(
        default=None, pattern=GSTIN, description="Null if not printed"
    )
    invoice_number: str
    issued: date
    due: date | None = Field(default=None, description="Null if no due date is printed")
    currency: str = Field(default="INR", description="ISO code, such as INR")
    items: list[LineItem]
    subtotal: Decimal
    tax_rate_percent: Decimal = Field(ge=0, description="For example 18 for GST at 18%")
    tax: Decimal
    total: Decimal = Field(description="The final amount payable as printed")

    def problems(self) -> list[str]:
        """Check the arithmetic. The model copies numbers; it's our job to check them."""
        found = []
        for n, item in enumerate(self.items, start=1):
            expected = (item.quantity * item.unit_price).quantize(PAISA)
            if expected != item.amount:
                found.append(
                    f"line {n}: {item.quantity} x {item.unit_price} = {expected}, not {item.amount}"
                )
        items_sum = sum((item.amount for item in self.items), Decimal(0))
        if items_sum != self.subtotal:
            found.append(
                f"lines add up to {items_sum}, but subtotal says {self.subtotal}"
            )
        expected_tax = (self.subtotal * self.tax_rate_percent / 100).quantize(PAISA)
        if abs(expected_tax - self.tax) > PAISA:  # allow one paisa of rounding
            found.append(
                f"{self.tax_rate_percent}% of {self.subtotal} is {expected_tax}, but tax says {self.tax}"
            )
        if self.subtotal + self.tax != self.total:
            found.append(
                f"subtotal + tax = {self.subtotal + self.tax}, but total says {self.total}"
            )
        if self.due and self.due < self.issued:
            found.append(
                f"due date {self.due} is before the invoice date {self.issued}"
            )
        return found
