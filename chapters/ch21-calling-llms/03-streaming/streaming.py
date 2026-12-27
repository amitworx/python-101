"""Chapter 21.3: streaming: show the answer as it is written.

Run it:
    uv run chapters/ch21-calling-llms/03-streaming/streaming.py
With ANTHROPIC_API_KEY set it streams from Claude; otherwise from a local stand-in.
"""

import os
import sys
import time
from collections.abc import Callable, Iterator

import anthropic
import openai

MODEL = "claude-opus-5-6"


def stream_claude(
    client: anthropic.Anthropic, prompt: str, on_text: Callable[[str], None]
) -> tuple[str, int]:
    """Call on_text with each piece as it arrives; return the full text and output tokens."""
    with client.messages.stream(
        model=MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            on_text(text)
        # the SDK assembles the complete message for you
        final = stream.get_final_message()
    text = "".join(b.text for b in final.content if b.type == "text")
    return text, final.usage.output_tokens


async def stream_claude_async(client: anthropic.AsyncAnthropic, prompt: str) -> str:
    """The same with the async client, for use inside FastAPI or asyncio programs."""
    pieces = []
    async with client.messages.stream(
        model=MODEL, max_tokens=4096, messages=[{"role": "user", "content": prompt}]
    ) as stream:
        async for text in stream.text_stream:
            pieces.append(text)
    return "".join(pieces)


def stream_openai(
    client: openai.OpenAI,
    prompt: str,
    on_text: Callable[[str], None],
    model: str = "gpt-6.3-astra",
) -> str:
    pieces = []
    for event in client.responses.create(model=model, input=prompt, stream=True):
        if event.type == "response.output_text.delta":
            on_text(event.delta)
            pieces.append(event.delta)
    return "".join(pieces)


def fake_stream(text: str, delay: float = 0.04) -> Iterator[str]:
    """A local stand-in that 'types' a reply word by word."""
    for word in text.split(" "):
        time.sleep(delay)
        yield word + " "


def show(piece: str) -> None:
    sys.stdout.write(piece)
    sys.stdout.flush()  # without flush, the terminal may wait and show everything at once


def main() -> None:
    prompt = (
        "Explain in three short sentences why streaming makes chat apps feel faster."
    )
    start = time.perf_counter()
    first: list[float] = []

    def on_text(piece: str) -> None:
        if not first:
            first.append(time.perf_counter() - start)
        show(piece)

    if os.environ.get("ANTHROPIC_API_KEY"):
        _, tokens = stream_claude(anthropic.Anthropic(), prompt, on_text)
    else:
        reply = "Streaming shows the first words almost at once. Readers start reading while the rest is written. The total time is the same, but the wait feels much shorter."
        for piece in fake_stream(reply):
            on_text(piece)
        tokens = len(reply) // 4
    total = time.perf_counter() - start
    print(
        f"\n\nfirst text after {first[0]:.2f} s, finished after {total:.2f} s, about {tokens} output tokens"
    )


if __name__ == "__main__":
    main()
