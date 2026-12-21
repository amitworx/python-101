"""Chapter 15.2: httpx — the modern HTTP client (sync and async).

Run it (uses a fake transport, so no internet needed):
    uv run chapters/ch15-web-and-apis/02-httpx/main.py
"""

import asyncio

import httpx

BASE_URL = "https://api.frankfurter.dev/v2"


def fake_frankfurter(request: httpx.Request) -> httpx.Response:
    """A stand-in for the real API, with the same response shapes."""
    if request.url.path.startswith("/v2/rate/"):
        base, quote = request.url.path.split("/")[-2:]
        rates = {("USD", "INR"): 83.12, ("EUR", "INR"): 90.4, ("GBP", "INR"): 105.3}
        if (base, quote) not in rates:
            return httpx.Response(
                422, json={"status": 422, "message": f"invalid currency: {quote}"}
            )
        return httpx.Response(
            200,
            json={
                "date": "2027-01-15",
                "base": base,
                "quote": quote,
                "rate": rates[base, quote],
            },
        )
    return httpx.Response(404, json={"message": "not found"})


def make_client(transport: httpx.BaseTransport | None = None) -> httpx.Client:
    return httpx.Client(
        base_url=BASE_URL,
        timeout=httpx.Timeout(10.0, connect=5.0),
        headers={"User-Agent": "python-101-examples/1.0"},
        transport=transport,
    )


def get_rate(client: httpx.Client, base: str, quote: str) -> float:
    response = client.get(f"/rate/{base.upper()}/{quote.upper()}")
    response.raise_for_status()  # turn 4xx/5xx into an exception
    return response.json()["rate"]


async def get_rates_async(
    bases: list[str], quote: str, transport: httpx.AsyncBaseTransport | None = None
) -> dict[str, float]:
    async with httpx.AsyncClient(base_url=BASE_URL, transport=transport) as client:
        responses = await asyncio.gather(
            *(client.get(f"/rate/{b}/{quote}") for b in bases)
        )
    return {b: r.json()["rate"] for b, r in zip(bases, responses, strict=True)}


def main() -> None:
    transport = httpx.MockTransport(fake_frankfurter)
    with make_client(transport) as client:
        response = client.get("/rate/USD/INR")
        print(response.status_code, response.headers["content-type"], response.json())
        print(response.request.method, response.request.url)
        print("1 USD =", get_rate(client, "usd", "inr"), "INR")
        try:
            get_rate(client, "usd", "abc")
        except httpx.HTTPStatusError as error:
            print(
                "HTTPStatusError:",
                error.response.status_code,
                error.response.json()["message"],
            )

    async_transport = httpx.MockTransport(fake_frankfurter)
    print(asyncio.run(get_rates_async(["USD", "EUR", "GBP"], "INR", async_transport)))


if __name__ == "__main__":
    main()
