"""Exercise 21.1: count tokens before you send, and compare with a rule of thumb."""

import anthropic


def rough_tokens(text: str) -> int:
    """About 4 characters per token for English; other languages often need more tokens."""
    return max(1, round(len(text) / 4))


def exact_tokens(
    client: anthropic.Anthropic, text: str, model: str = "claude-opus-5-5"
) -> int:
    """Ask the API (free of charge) how many input tokens a request would use."""
    result = client.messages.count_tokens(
        model=model, messages=[{"role": "user", "content": text}]
    )
    return result.input_tokens
