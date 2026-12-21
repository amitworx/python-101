"""Chapter 22.4: the code under test: turning product reviews into structured summaries.

Run it (works without an API key; set ANTHROPIC_API_KEY to call Claude):
    uv run chapters/ch22-structured-output-and-tools/04-testing-llm-code/reviews.py
"""

import os
from typing import Literal

import anthropic
from pydantic import BaseModel, Field, ValidationError

MODEL = "claude-opus-5-5"
Sentiment = Literal["positive", "negative", "mixed"]


class ReviewSummary(BaseModel):
    sentiment: Sentiment
    stars: int = Field(
        ge=1, le=5, description="The star rating the review implies, 1 to 5"
    )
    summary: str = Field(description="One sentence, at most 20 words")
    issues: list[str] = Field(
        default_factory=list, description="Problems the reviewer mentions"
    )


class ReviewError(Exception):
    pass


SYSTEM = """You summarise customer reviews for an online shop's product team.
Be faithful to the review: don't add problems or praise that aren't in it.
If the review praises some things and criticises others, the sentiment is "mixed"."""


def build_prompt(review: str, product: str) -> str:
    """Pure function: easy to test, and the part you'll change most often."""
    review = review.strip()
    if not review:
        raise ReviewError("The review is empty.")
    return f"<product>{product}</product>\n<review>\n{review}\n</review>"


def summarise(client: anthropic.Anthropic, review: str, product: str) -> ReviewSummary:
    try:
        response = client.messages.parse(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM,
            messages=[{"role": "user", "content": build_prompt(review, product)}],
            output_format=ReviewSummary,
        )
    except ValidationError as exc:
        raise ReviewError("The answer didn't match the schema.") from exc
    except anthropic.APIError as exc:
        raise ReviewError(f"The API call failed: {exc}") from exc
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise ReviewError("No summary was produced.")
    return response.parsed_output


def main() -> None:
    print(
        build_prompt(
            "  Great sound, but the strap broke in a week.  ", "Bluetooth speaker"
        )
    )
    if os.environ.get("ANTHROPIC_API_KEY"):
        summary = summarise(
            anthropic.Anthropic(),
            "Great sound, but the strap broke in a week.",
            "Speaker",
        )
        print(summary.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
