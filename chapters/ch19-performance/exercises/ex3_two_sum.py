"""Exercise 19.3: find two prices that add up to a budget."""


def two_sum_pairs(prices: list[int], budget: int) -> tuple[int, int] | None:
    """O(n²): try every pair."""
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            if prices[i] + prices[j] == budget:
                return i, j
    return None


def two_sum(prices: list[int], budget: int) -> tuple[int, int] | None:
    """O(n): remember where each price was seen; look up the partner in a dict."""
    seen: dict[int, int] = {}
    for j, price in enumerate(prices):
        partner = budget - price
        if partner in seen:
            return seen[partner], j
        seen.setdefault(price, j)
    return None
