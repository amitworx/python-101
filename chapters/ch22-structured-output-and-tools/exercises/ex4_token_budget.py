"""Exercise 4: a tool loop that stops when it has used its token budget."""

from collections.abc import Callable
from typing import Any

import anthropic

MODEL = "claude-opus-5-5"


class BudgetExceeded(Exception):
    pass


def run_with_budget(
    client: anthropic.Anthropic,
    question: str,
    tools: list[dict[str, Any]],
    run_tool: Callable[[str, dict[str, Any]], str],
    *,
    token_budget: int,
) -> tuple[str, int]:
    """Return (answer, tokens used). Every request re-sends the history, so costs grow each step."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    used = 0
    while True:
        response = client.messages.create(
            model=MODEL, max_tokens=2048, tools=tools, messages=messages
        )
        used += response.usage.input_tokens + response.usage.output_tokens
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text"), used
        if used >= token_budget:
            raise BudgetExceeded(
                f"Used {used:,} of {token_budget:,} tokens without finishing."
            )
        messages.append({"role": "assistant", "content": response.content})
        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": b.id,
                        "content": run_tool(b.name, b.input),
                    }
                    for b in response.content
                    if b.type == "tool_use"
                ],
            }
        )
