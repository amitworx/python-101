"""Exercise 2.2: an aligned price list with a total."""

PRODUCTS = [("Keyboard", 1499.0), ("Mouse", 649.5), ("27-inch monitor", 18990.0)]


def price_list(products: list[tuple[str, float]]) -> str:
    lines = [f"{name:<18}{price:>12,.2f}" for name, price in products]
    lines.append("-" * 30)
    lines.append(f"{'Total':<18}{sum(p for _, p in products):>12,.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(price_list(PRODUCTS))
