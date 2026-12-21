"""Ways to test a FastAPI app: TestClient, dependency overrides, mocked HTTP and async tests."""

from collections.abc import Iterator
from decimal import Decimal

import httpx
import main
import pytest
from fastapi.testclient import TestClient
from main import FrankfurterRates, app, get_rates

BASKET = {
    "items": [
        {"name": "Notebook", "price_inr": "120.50", "quantity": 2},
        {"name": "Pen", "price_inr": "35"},
    ]
}


class FakeRates:
    """A stand-in for the real service: fixed answers, and it remembers what it was asked."""

    def __init__(self, rates: dict[str, str]) -> None:
        self.rates = {k: Decimal(v) for k, v in rates.items()}
        self.calls: list[tuple[str, str]] = []

    def rate(self, base: str, quote: str) -> Decimal:
        self.calls.append((base, quote))
        if quote not in self.rates:
            raise httpx.ConnectError("service down")
        return self.rates[quote]


@pytest.fixture
def fake_rates() -> Iterator[FakeRates]:
    fake = FakeRates({"USD": "0.0118", "EUR": "0.0109"})
    app.dependency_overrides[get_rates] = lambda: fake
    yield fake
    app.dependency_overrides.clear()  # never leak an override into other tests


@pytest.fixture
def client(fake_rates: FakeRates) -> TestClient:
    return TestClient(app)


def test_inr_needs_no_rate(client: TestClient, fake_rates: FakeRates) -> None:
    body = client.post("/price", json=BASKET).json()
    assert body == {
        "total_inr": "276.00",
        "currency": "INR",
        "rate": "1",
        "total": "276.00",
    }
    assert fake_rates.calls == []


def test_converts_with_rate(client: TestClient, fake_rates: FakeRates) -> None:
    body = client.post("/price", json=BASKET | {"currency": "USD"}).json()
    assert body["total"] == "3.26"  # 276 x 0.0118 = 3.2568, rounded half up
    assert fake_rates.calls == [("INR", "USD")]


def test_service_down_gives_503(client: TestClient) -> None:
    response = client.post("/price", json=BASKET | {"currency": "GBP"})
    assert response.status_code == 503
    assert "unavailable" in response.json()["detail"]


@pytest.mark.parametrize(
    "bad",
    [
        {"items": []},
        {"items": [{"name": "Pen", "price_inr": "0"}]},
        {"items": [{"name": "Pen", "price_inr": "1.999"}]},
        BASKET | {"currency": "usd"},
    ],
)
def test_validation(client: TestClient, bad: dict) -> None:
    assert client.post("/price", json=bad).status_code == 422


def test_real_provider_with_mock_transport() -> None:
    """Test FrankfurterRates itself, without the internet (Chapter 15's technique)."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v2/rate/INR/USD"
        return httpx.Response(
            200,
            json={"date": "2026-12-18", "base": "INR", "quote": "USD", "rate": 0.0118},
        )

    client = httpx.Client(
        base_url="https://api.frankfurter.dev", transport=httpx.MockTransport(handler)
    )
    assert FrankfurterRates(client).rate("INR", "USD") == Decimal("0.0118")


def test_default_dependency_is_the_real_provider() -> None:
    assert isinstance(main.get_rates(), FrankfurterRates)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_async_client(fake_rates: FakeRates) -> None:
    """For async tests (or async code in the test), call the app through httpx directly."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        health = await client.get("/health")
        quote = await client.post("/price", json=BASKET | {"currency": "EUR"})
    assert health.json() == {"status": "ok"}
    assert quote.json()["total"] == "3.01"  # 276 x 0.0109 = 3.0084
