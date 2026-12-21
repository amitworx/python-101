"""Chapter 22.2: tool calling: letting the model ask your Python code for help.

Run it (works without an API key; set ANTHROPIC_API_KEY to call Claude):
    uv run chapters/ch22-structured-output-and-tools/02-tool-calling/main.py
"""

import json
import os
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import anthropic
from anthropic import beta_tool

MODEL = "claude-opus-5-5"

# Rupees per unit of each currency. A real app would fetch these (Chapter 15).
RATES_IN_INR = {
    "INR": Decimal(1),
    "USD": Decimal("86.50"),
    "EUR": Decimal("94.20"),
    "GBP": Decimal("109.80"),
}


class ToolError(Exception):
    """A tool couldn't do what was asked; the message goes back to the model."""


# --- The tools: ordinary, testable Python functions ---------------------------------


def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert an amount of money between currencies at today's rates.

    Call this whenever the user asks what an amount is worth in another currency.

    Args:
        amount: How much money, in from_currency.
        from_currency: ISO code of the currency to convert from, such as USD.
        to_currency: ISO code of the currency to convert to, such as INR.
    """
    try:
        rate = RATES_IN_INR[from_currency.upper()] / RATES_IN_INR[to_currency.upper()]
    except KeyError as exc:
        known = ", ".join(RATES_IN_INR)
        raise ToolError(
            f"Unknown currency {exc.args[0]}. Known currencies: {known}."
        ) from None
    result = (Decimal(str(amount)) * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return f"{amount} {from_currency.upper()} = {result} {to_currency.upper()}"


def days_until(day: str, today: date | None = None) -> str:
    """Count the days from today until a date.

    Call this when the user asks how long it is until a date or event.

    Args:
        day: The date, as YYYY-MM-DD.
    """
    try:
        target = date.fromisoformat(day)
    except ValueError:
        raise ToolError(f"{day!r} is not a date in YYYY-MM-DD form.") from None
    today = today or date.today()
    return f"{(target - today).days} days from {today} to {target}"


# --- Describing the tools to the model ---------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "name": "convert_currency",
        "description": "Convert an amount of money between currencies at today's rates. "
        "Call this whenever the user asks what an amount is worth in another currency.",
        "strict": True,  # the model's arguments are guaranteed to match the schema
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {
                    "type": "number",
                    "description": "How much money, in from_currency",
                },
                "from_currency": {"type": "string", "enum": list(RATES_IN_INR)},
                "to_currency": {"type": "string", "enum": list(RATES_IN_INR)},
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False,
        },
    },
    {
        "name": "days_until",
        "description": "Count the days from today until a date. "
        "Call this when the user asks how long it is until a date or event.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"day": {"type": "string", "format": "date"}},
            "required": ["day"],
            "additionalProperties": False,
        },
    },
]

FUNCTIONS = {"convert_currency": convert_currency, "days_until": days_until}


def run_tool(name: str, args: dict[str, Any]) -> tuple[str, bool]:
    """Run one tool call. Returns (result text, is_error); errors are reported, not raised."""
    function = FUNCTIONS.get(name)
    if function is None:
        return f"There is no tool called {name!r}.", True
    try:
        return function(**args), False
    except ToolError as exc:
        return str(exc), True
    except TypeError as exc:  # wrong or missing arguments
        return f"Bad arguments for {name}: {exc}", True


# --- One round trip: question -> tool calls -> results -> answer --------------------


def ask_with_tools(client: anthropic.Anthropic, question: str) -> str:
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    response = client.messages.create(
        model=MODEL, max_tokens=4096, tools=TOOLS, messages=messages
    )
    if response.stop_reason == "tool_use":
        # 1. keep the model's turn exactly as it came, tool_use blocks included
        messages.append({"role": "assistant", "content": response.content})
        # 2. run every requested tool, and send all the results back in one user turn
        results = []
        for block in response.content:
            if block.type == "tool_use":
                text, is_error = run_tool(block.name, block.input)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": text,
                        "is_error": is_error,
                    }
                )
        messages.append({"role": "user", "content": results})
        # 3. ask again: now the model can answer using the results
        response = client.messages.create(
            model=MODEL, max_tokens=4096, tools=TOOLS, messages=messages
        )
    return "".join(b.text for b in response.content if b.type == "text")


def main() -> None:
    print(
        "A schema generated from the function's signature and docstring by @beta_tool:"
    )
    print(json.dumps(beta_tool(convert_currency).to_dict(), indent=2))
    print()

    # What a tool call looks like, and what we send back
    call = {
        "type": "tool_use",
        "id": "toolu_01",
        "name": "convert_currency",
        "input": {"amount": 250, "from_currency": "USD", "to_currency": "INR"},
    }
    text, is_error = run_tool(call["name"], call["input"])
    print("model asks: ", json.dumps(call))
    print(
        "we answer:  ",
        json.dumps(
            {
                "type": "tool_result",
                "tool_use_id": call["id"],
                "content": text,
                "is_error": is_error,
            }
        ),
    )
    text, is_error = run_tool(
        "convert_currency", {"amount": 10, "from_currency": "JPY", "to_currency": "INR"}
    )
    print("bad input:  ", text, f"(is_error={is_error})")

    if os.environ.get("ANTHROPIC_API_KEY"):
        question = "My course costs 250 US dollars. How much is that in rupees, and how many days until 1 March 2027?"
        print()
        print(ask_with_tools(anthropic.Anthropic(), question))


if __name__ == "__main__":
    main()
