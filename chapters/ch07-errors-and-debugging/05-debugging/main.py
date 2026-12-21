"""Chapter 7.5: debugging with breakpoint() and the VS Code debugger.

This function has a bug. Find it with the debugger:
    uv run chapters/ch07-errors-and-debugging/05-debugging/main.py

Uncomment the breakpoint() line, run again, and try these pdb commands:
    p total, p price      print values        n   next line
    s                     step into a call    c   continue
    l                     list code           q   quit
"""


def cart_total_buggy(prices: list[float], discount_percent: float) -> float:
    total = 0
    for price in prices:
        # breakpoint()
        total = price  # BUG: should be total += price
    return total * (1 - discount_percent / 100)


def cart_total(prices: list[float], discount_percent: float) -> float:
    total = 0.0
    for price in prices:
        total += price
    return round(total * (1 - discount_percent / 100), 2)


def main() -> None:
    prices = [499.0, 1299.0, 250.0]
    print("buggy:", cart_total_buggy(prices, 10))
    print("fixed:", cart_total(prices, 10))


if __name__ == "__main__":
    main()
