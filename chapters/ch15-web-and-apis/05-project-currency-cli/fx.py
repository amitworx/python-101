"""Chapter 15.5 mini project: `fx`, a currency converter for the command line.

Uses the free Frankfurter API (https://frankfurter.dev, no key needed), caches
rates on disk for the day, and falls back to the cache when you're offline.

Run it:
    uv run chapters/ch15-web-and-apis/05-project-currency-cli/fx.py 100 USD INR
    uv run chapters/ch15-web-and-apis/05-project-currency-cli/fx.py 2500 INR EUR GBP USD
"""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

import httpx

API = "https://api.frankfurter.dev/v2"
CACHE = Path.home() / ".cache" / "py101-fx.json"


class FxError(Exception):
    pass


@dataclass(frozen=True)
class Quote:
    base: str
    quote: str
    rate: Decimal
    date: str
    from_cache: bool = False

    def convert(self, amount: Decimal) -> Decimal:
        return (amount * self.rate).quantize(Decimal("0.01"))


class RateCache:
    """Rates saved as {"YYYY-MM-DD": {"USD/INR": {"rate": "83.12", "date": "..."}}}."""

    def __init__(self, path: Path, today: date) -> None:
        self.path = path
        self.today = today.isoformat()
        try:
            self.data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError, json.JSONDecodeError:
            self.data = {}

    def get(self, base: str, quote: str, any_day: bool = False) -> Quote | None:
        days = sorted(self.data, reverse=True) if any_day else [self.today]
        for day in days:
            hit = self.data.get(day, {}).get(f"{base}/{quote}")
            if hit:
                return Quote(
                    base, quote, Decimal(hit["rate"]), hit["date"], from_cache=True
                )
        return None

    def put(self, q: Quote) -> None:
        self.data.setdefault(self.today, {})[f"{q.base}/{q.quote}"] = {
            "rate": str(q.rate),
            "date": q.date,
        }
        self.data = {
            day: self.data[day] for day in sorted(self.data)[-7:]
        }  # keep a week
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")


def fetch_quote(client: httpx.Client, base: str, quote: str) -> Quote:
    response = client.get(f"/rate/{base}/{quote}")
    if response.status_code in (404, 422):
        raise FxError(
            response.json().get("message", f"unknown currency pair {base}/{quote}")
        )
    response.raise_for_status()
    body = response.json()
    # parse_float=Decimal would be nicer, but httpx parses JSON for us; str() keeps the digits
    return Quote(body["base"], body["quote"], Decimal(str(body["rate"])), body["date"])


def get_quote(client: httpx.Client, cache: RateCache, base: str, quote: str) -> Quote:
    if base == quote:
        return Quote(base, quote, Decimal(1), cache.today)
    if cached := cache.get(base, quote):
        return cached
    try:
        fresh = fetch_quote(client, base, quote)
    except httpx.TransportError:
        stale = cache.get(base, quote, any_day=True)
        if stale is None:
            raise FxError(
                "can't reach the rates service, and there's no saved rate"
            ) from None
        return stale
    cache.put(fresh)
    return fresh


def amount(text: str) -> Decimal:
    """argparse only catches ValueError and TypeError, and Decimal raises neither."""
    try:
        value = Decimal(text.replace(",", ""))
    except ArithmeticError:
        raise argparse.ArgumentTypeError(f"not a number: {text!r}") from None
    if not value.is_finite() or value < 0:
        raise argparse.ArgumentTypeError("amount must be a positive number")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fx", description="Convert between currencies."
    )
    parser.add_argument("amount", type=amount)
    parser.add_argument(
        "base", type=str.upper, help="currency to convert from, e.g. USD"
    )
    parser.add_argument(
        "quotes", type=str.upper, nargs="+", help="one or more currencies to convert to"
    )
    return parser


def main(
    argv: Sequence[str] | None = None,
    transport: httpx.BaseTransport | None = None,
    cache_path: Path = CACHE,
    today: date | None = None,
) -> int:
    args = build_parser().parse_args(argv)
    cache = RateCache(cache_path, today or date.today())
    with httpx.Client(base_url=API, timeout=10, transport=transport) as client:
        try:
            for code in args.quotes:
                q = get_quote(client, cache, args.base, code)
                note = (
                    f"  (saved rate from {q.date})"
                    if q.from_cache and q.date != cache.today
                    else ""
                )
                print(
                    f"{args.amount:,.2f} {q.base} = {q.convert(args.amount):,.2f} {q.quote}   @ {q.rate}{note}"
                )
        except FxError as error:
            print(f"fx: {error}", file=sys.stderr)
            return 1
    return 0


def demo_transport() -> httpx.MockTransport:
    """Sample rates so the demo works offline. Pass --live to use the real API."""
    rates = {
        "USD/INR": 83.12,
        "INR/EUR": 0.01106,
        "INR/GBP": 0.0095,
        "INR/USD": 0.01203,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        base, quote = request.url.path.split("/")[-2:]
        if f"{base}/{quote}" not in rates:
            return httpx.Response(
                422, json={"status": 422, "message": f"invalid currency: {quote}"}
            )
        return httpx.Response(
            200,
            json={
                "date": "2027-01-15",
                "base": base,
                "quote": quote,
                "rate": rates[f"{base}/{quote}"],
            },
        )

    return httpx.MockTransport(handler)


if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--live" in argv:
        argv.remove("--live")
        sys.exit(main(argv))
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        sys.exit(
            main(argv, demo_transport(), Path(folder) / "cache.json", date(2027, 1, 15))
        )
