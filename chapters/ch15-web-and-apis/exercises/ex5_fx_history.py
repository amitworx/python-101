"""Exercise 15.5: a month of exchange rates from Frankfurter's /v2/rates endpoint."""

from datetime import date
from decimal import Decimal

import httpx


def history(
    client: httpx.Client, base: str, quote: str, start: date, end: date
) -> list[tuple[str, Decimal]]:
    response = client.get(
        "/rates",
        params={
            "base": base,
            "quotes": quote,
            "from": start.isoformat(),
            "to": end.isoformat(),
        },
    )
    response.raise_for_status()
    return [(row["date"], Decimal(str(row["rate"]))) for row in response.json()]


def summary(series: list[tuple[str, Decimal]]) -> str:
    if not series:
        return "no data"
    rates = [r for _, r in series]
    change = (rates[-1] - rates[0]) / rates[0] * 100
    return (
        f"{len(rates)} days, low {min(rates)}, high {max(rates)}, change {change:+.2f}%"
    )


def fake_rates() -> httpx.MockTransport:
    rows = [
        ("2027-01-04", 83.0),
        ("2027-01-05", 83.4),
        ("2027-01-06", 82.9),
        ("2027-01-07", 83.83),
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        p = request.url.params
        return httpx.Response(
            200,
            json=[
                {"date": d, "base": p["base"], "quote": p["quotes"], "rate": r}
                for d, r in rows
                if p["from"] <= d <= p["to"]
            ],
        )

    return httpx.MockTransport(handler)


if __name__ == "__main__":
    with httpx.Client(
        base_url="https://api.frankfurter.dev/v2", transport=fake_rates()
    ) as c:
        print(summary(history(c, "USD", "INR", date(2027, 1, 1), date(2027, 1, 31))))
