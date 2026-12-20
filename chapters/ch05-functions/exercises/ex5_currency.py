"""Exercise 5.5: currency conversion with rates passed in, so they're easy to update."""

# Example rates: how many of each currency one US dollar buys. Real rates
# change every minute; in Chapter 15 you'll fetch live ones from an API.
EXAMPLE_RATES = {"USD": 1.0, "INR": 85.0, "EUR": 0.92, "GBP": 0.79}


def convert_currency(
    amount: float, src: str, dst: str, rates: dict[str, float] = EXAMPLE_RATES
) -> float:
    src, dst = src.upper(), dst.upper()
    for code in (src, dst):
        if code not in rates:
            raise ValueError(f"no rate for {code}")
    return round(amount / rates[src] * rates[dst], 2)


if __name__ == "__main__":
    print(convert_currency(100, "usd", "inr"))
    print(convert_currency(5000, "INR", "EUR"))
