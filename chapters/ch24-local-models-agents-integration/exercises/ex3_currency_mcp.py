"""Exercise 3: turn Chapter 22's currency tool into an MCP server, with a resource of rates."""

import json
from decimal import ROUND_HALF_UP, Decimal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

RATES_IN_INR = {
    "INR": Decimal(1),
    "USD": Decimal("86.50"),
    "EUR": Decimal("94.20"),
    "GBP": Decimal("109.80"),
}

mcp = MCPServer("currency")


@mcp.tool()
def convert(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money between INR, USD, EUR and GBP at today's rates."""
    try:
        rate = RATES_IN_INR[from_currency.upper()] / RATES_IN_INR[to_currency.upper()]
    except KeyError as exc:
        raise ToolError(
            f"Unknown currency {exc.args[0]}; use one of {', '.join(RATES_IN_INR)}"
        ) from None
    result = (Decimal(str(amount)) * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return f"{amount:g} {from_currency.upper()} = {result} {to_currency.upper()}"


@mcp.resource("rates://today")
def rates() -> str:
    """Today's rates, in rupees per unit."""
    return json.dumps({code: str(rate) for code, rate in RATES_IN_INR.items()})


if __name__ == "__main__":
    mcp.run()
