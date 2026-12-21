"""Exercise 5: rerank: fetch 10 candidates cheaply, then let a model pick the best 3."""

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-5-5"


class Ranking(BaseModel):
    best: list[int] = Field(description="Passage numbers, most relevant first")


def rerank(
    client: anthropic.Anthropic, question: str, passages: list[str], top: int = 3
) -> list[int]:
    """Return the indexes (from 0) of the most relevant passages, best first."""
    numbered = "\n".join(
        f'<passage n="{n}">{p}</passage>' for n, p in enumerate(passages, start=1)
    )
    response = client.messages.parse(
        model=MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": f"{numbered}\n<question>{question}</question>\n"
                f"List the numbers of up to {top} passages that help answer the question, best first. "
                "Leave out passages that don't help.",
            }
        ],
        output_format=Ranking,
    )
    chosen = response.parsed_output.best if response.parsed_output else []
    # ignore invented numbers
    valid = [n - 1 for n in dict.fromkeys(chosen) if 1 <= n <= len(passages)]
    return valid[:top]
