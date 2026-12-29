"""Chapter 21.5: errors, retries, timeouts, costs and caching for LLM calls.

Run it:
    uv run chapters/ch21-calling-llms/05-errors-retries-costs/llm_calls.py
"""

import hashlib
import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

import anthropic

MODEL = "claude-opus-5-6"

# US dollars per million tokens, from Anthropic's pricing page in December 2026.
# Prices change: check https://www.anthropic.com/pricing before relying on them.
PRICES: dict[str, dict[str, Decimal]] = {
    "claude-opus-5-6": {
        "input": Decimal("4.00"),
        "output": Decimal("20.00"),
        "cache_read": Decimal("0.20"),
    },
    "claude-sonnet-5-6": {
        "input": Decimal("2.00"),
        "output": Decimal("10.00"),
        "cache_read": Decimal("0.10"),
    },
}
MILLION = Decimal(1_000_000)


class LLMError(Exception):
    """A failure explained in words a user (or a log reader) can act on."""


@dataclass(frozen=True)
class Answer:
    text: str
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    truncated: bool  # stopped because it hit max_tokens


def make_client(*, timeout: float = 60.0, max_retries: int = 3) -> anthropic.Anthropic:
    """The SDK retries 429s, 5xx errors and dropped connections itself, with backoff."""
    return anthropic.Anthropic(timeout=timeout, max_retries=max_retries)


def ask(
    client: anthropic.Anthropic,
    prompt: str,
    *,
    max_tokens: int = 2048,
    system: str = "",
) -> Answer:
    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system or anthropic.omit,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError as exc:  # most specific first
        raise LLMError(
            "The API key is missing or wrong. Set ANTHROPIC_API_KEY or run `ant auth login`."
        ) from exc
    except anthropic.NotFoundError as exc:
        raise LLMError(f"No such model: {MODEL}. Check the name.") from exc
    except anthropic.BadRequestError as exc:
        raise LLMError(f"The request was rejected: {exc.message}") from exc
    except anthropic.RateLimitError as exc:
        raise LLMError(
            "Rate limit reached even after retries. Slow down or try later."
        ) from exc
    except anthropic.APIStatusError as exc:
        raise LLMError(
            f"The API returned an error ({exc.status_code}). Try again later."
        ) from exc
    except anthropic.APIConnectionError as exc:  # includes timeouts
        raise LLMError(
            "Couldn't reach the API. Check the internet connection."
        ) from exc

    if response.stop_reason == "refusal":
        raise LLMError("The model declined this request.")
    text = "".join(block.text for block in response.content if block.type == "text")
    usage = response.usage
    return Answer(
        text,
        usage.input_tokens,
        usage.output_tokens,
        usage.cache_read_input_tokens or 0,
        truncated=response.stop_reason == "max_tokens",
    )


def cost(answer: Answer, model: str = MODEL) -> Decimal:
    p = PRICES[model]
    return (
        answer.input_tokens * p["input"]
        + answer.output_tokens * p["output"]
        + answer.cache_read_tokens * p["cache_read"]
    ) / MILLION


@dataclass
class Budget:
    """Stop before spending more than you meant to."""

    limit_usd: Decimal
    spent_usd: Decimal = Decimal(0)
    calls: int = 0

    def record(self, answer: Answer, model: str = MODEL) -> None:
        self.spent_usd += cost(answer, model)
        self.calls += 1

    def check(self) -> None:
        if self.spent_usd >= self.limit_usd:
            raise LLMError(
                f"Budget of ${self.limit_usd} used up after {self.calls} calls (${self.spent_usd:.4f})."
            )


@dataclass
class DiskCache:
    """Same question, same answer: never pay twice. The key is a hash of everything sent."""

    folder: Path
    hits: int = 0
    misses: int = 0

    def key(self, **request: Any) -> str:
        return hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()

    def get_or_ask(
        self, client: anthropic.Anthropic, prompt: str, **options: Any
    ) -> Answer:
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.folder / f"{self.key(model=MODEL, prompt=prompt, **options)}.json"
        if path.exists():
            self.hits += 1
            return Answer(**json.loads(path.read_text(encoding="utf-8")))
        self.misses += 1
        answer = ask(client, prompt, **options)
        path.write_text(json.dumps(answer.__dict__), encoding="utf-8")
        return answer


def ask_with_fallback(client: anthropic.Anthropic, prompt: str) -> str:
    """If the model declines on safety grounds, let the API retry on a suitable other model.

    This is a beta feature: the `betas` list turns it on for this request only.
    """
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=2048,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        raise LLMError("The request was declined, even after the fallback.")
    return "".join(b.text for b in response.content if b.type == "text")


def main() -> None:
    examples = [
        Answer("", 1_200, 400, 0, False),
        Answer("", 50_000, 800, 0, False),
        Answer("", 2_000, 800, 48_000, False),
    ]
    print(
        f"{'input':>8} {'output':>7} {'cached':>7} {'Opus 5.6':>10} {'Sonnet 5.6':>11}"
    )
    for a in examples:
        print(
            f"{a.input_tokens:>8,} {a.output_tokens:>7,} {a.cache_read_tokens:>7,} {cost(a):>10.4f} {cost(a, 'claude-sonnet-5-6'):>11.4f}"
        )
    daily = cost(examples[0]) * 500 * 30
    print(
        f"\na chatbot answering 500 short questions a day on Opus 5.6: about ${daily:.2f} a month"
    )


if __name__ == "__main__":
    main()
