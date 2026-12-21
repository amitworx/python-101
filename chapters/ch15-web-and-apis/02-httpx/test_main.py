import asyncio

import httpx
import pytest
from main import fake_frankfurter, get_rate, get_rates_async, make_client


@pytest.fixture
def client():
    with make_client(httpx.MockTransport(fake_frankfurter)) as c:
        yield c


def test_rate(client):
    assert get_rate(client, "usd", "inr") == 83.12


def test_error_status_raises(client):
    with pytest.raises(httpx.HTTPStatusError) as info:
        get_rate(client, "USD", "XYZ")
    assert info.value.response.status_code == 422


def test_client_sends_headers():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"rate": 1.0})

    with make_client(httpx.MockTransport(handler)) as c:
        get_rate(c, "a", "b")
    assert seen[0].headers["user-agent"] == "python-101-examples/1.0"
    assert str(seen[0].url) == "https://api.frankfurter.dev/v2/rate/A/B"


def test_timeout_errors_surface():
    def handler(request):
        raise httpx.ConnectTimeout("too slow", request=request)

    with (
        make_client(httpx.MockTransport(handler)) as c,
        pytest.raises(httpx.TimeoutException),
    ):
        get_rate(c, "USD", "INR")


def test_async():
    rates = asyncio.run(
        get_rates_async(["USD", "GBP"], "INR", httpx.MockTransport(fake_frankfurter))
    )
    assert rates == {"USD": 83.12, "GBP": 105.3}
