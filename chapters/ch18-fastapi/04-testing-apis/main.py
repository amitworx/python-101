"""Chapter 18.4: an API that is easy to test.

The price API converts a basket's total into another currency using an
exchange-rate service. The service is a dependency, so tests can swap it.

Run it:
    uv run fastapi dev chapters/ch18-fastapi/04-testing-apis/main.py
"""

from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from typing import Annotated, Protocol

import httpx
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field


class RateProvider(Protocol):
    def rate(self, base: str, quote: str) -> Decimal: ...


class FrankfurterRates:
    """The real provider (Chapter 15's API). Tests never call it."""

    def __init__(self, client: httpx.Client | None = None) -> None:
        self.client = client or httpx.Client(
            base_url="https://api.frankfurter.dev", timeout=5
        )

    def rate(self, base: str, quote: str) -> Decimal:
        response = self.client.get(f"/v2/rate/{base}/{quote}")
        response.raise_for_status()
        return Decimal(str(response.json()["rate"]))


@lru_cache  # one client, reused for every request
def get_rates() -> RateProvider:
    return FrankfurterRates()


class Item(BaseModel):
    name: str
    price_inr: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    quantity: Annotated[int, Field(ge=1)] = 1


class Basket(BaseModel):
    items: Annotated[list[Item], Field(min_length=1)]
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] = "INR"


class PriceQuote(BaseModel):
    total_inr: Decimal
    currency: str
    rate: Decimal
    total: Decimal


app = FastAPI(title="Price API")


@app.post("/price")
def price(
    basket: Basket, rates: Annotated[RateProvider, Depends(get_rates)]
) -> PriceQuote:
    total_inr = sum((i.price_inr * i.quantity for i in basket.items), Decimal("0"))
    if basket.currency == "INR":
        rate = Decimal("1")
    else:
        try:
            rate = rates.rate("INR", basket.currency)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                "Exchange rates are unavailable, try again later",
            ) from exc
    total = (total_inr * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return PriceQuote(
        total_inr=total_inr, currency=basket.currency, rate=rate, total=total
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
