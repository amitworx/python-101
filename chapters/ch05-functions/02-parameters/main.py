"""Chapter 5.2: positional, keyword, default, *args and **kwargs parameters.

Run it:
    uv run chapters/ch05-functions/02-parameters/main.py
"""


def price_with_tax(price: float, rate: float = 18.0) -> float:
    """`rate` has a default, so callers may leave it out."""
    return round(price * (1 + rate / 100), 2)


def make_label(name: str, *, uppercase: bool = False, prefix: str = "") -> str:
    """Parameters after * are keyword-only: callers must name them."""
    text = f"{prefix}{name}"
    return text.upper() if uppercase else text


def distance(x: float, y: float, /) -> float:
    """Parameters before / are positional-only: callers can't name them."""
    return (x**2 + y**2) ** 0.5


def average(*numbers: float) -> float:
    """*numbers collects any number of positional arguments into a tuple."""
    if not numbers:
        raise ValueError("average() needs at least one number")
    return sum(numbers) / len(numbers)


def html_tag(tag: str, text: str, **attributes: str) -> str:
    """**attributes collects any extra keyword arguments into a dict."""
    attrs = "".join(f' {key}="{value}"' for key, value in attributes.items())
    return f"<{tag}{attrs}>{text}</{tag}>"


def add_item(item: str, basket: list[str] | None = None) -> list[str]:
    """The safe way to default to a new empty list each call."""
    if basket is None:
        basket = []
    basket.append(item)
    return basket


def add_item_buggy(item: str, basket: list[str] = []) -> list[str]:  # noqa: B006
    """BUG: the default list is created once and shared between calls."""
    basket.append(item)
    return basket


def main() -> None:
    print(price_with_tax(1000))
    print(price_with_tax(1000, 5))
    print(price_with_tax(rate=12, price=500))
    print(make_label("tea", uppercase=True, prefix="Item: "))
    print(distance(3, 4))
    print(average(4, 8, 15, 16, 23, 42))
    scores = [70, 80, 90]
    print(average(*scores))  # * also UNPACKS a list into arguments
    print(html_tag("a", "Docs", href="https://docs.python.org", target="_blank"))
    options = {"class": "note", "id": "first"}
    print(html_tag("p", "Hello", **options))  # ** unpacks a dict
    print(add_item_buggy("a"), add_item_buggy("b"))
    print(add_item("a"), add_item("b"))


if __name__ == "__main__":
    main()
