"""Chapter 24.1: running language models on your own computer with Ollama.

Install Ollama from https://ollama.com, then download a small model once:
    ollama pull qwen3.5:4b
Run it:
    uv run chapters/ch24-local-models-agents-integration/01-ollama-local-models/local_models.py
"""

import time
from collections.abc import Callable, Iterator
from typing import Literal

import anthropic
import httpx
import ollama
from pydantic import BaseModel, ValidationError

HOST = "http://localhost:11434"  # where the Ollama server listens
MODEL = "qwen3.5:4b"  # about 3 GB; fine on a laptop with 16 GB of memory


def is_running(client: ollama.Client) -> bool:
    try:
        client.list()
    except httpx.ConnectError, ConnectionError:
        return False
    return True


def installed_models(client: ollama.Client) -> list[str]:
    return sorted(m.model for m in client.list().models if m.model)


def ask(
    client: ollama.Client, question: str, *, system: str = "", model: str = MODEL
) -> str:
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": question})
    response = client.chat(model=model, messages=messages)
    return response.message.content or ""


def stream(client: ollama.Client, question: str, model: str = MODEL) -> Iterator[str]:
    """Yield the answer piece by piece, as in Chapter 21."""
    for part in client.chat(
        model=model, messages=[{"role": "user", "content": question}], stream=True
    ):
        if part.message.content:
            yield part.message.content


class Sentiment(BaseModel):
    label: Literal["positive", "negative", "mixed"]
    reason: str


def classify(client: ollama.Client, review: str, model: str = MODEL) -> Sentiment:
    """Structured output: Ollama constrains the reply to the JSON Schema we send."""
    response = client.chat(
        model=model,
        messages=[
            {
                "role": "user",
                "content": f"Classify the sentiment of this review:\n{review}",
            }
        ],
        format=Sentiment.model_json_schema(),
        options={"temperature": 0},  # local models still accept sampling settings
    )
    try:
        return Sentiment.model_validate_json(response.message.content or "")
    except ValidationError as exc:  # small models slip more often: always validate
        raise ValueError(f"Bad reply from {model}: {exc.errors()[0]['msg']}") from exc


def claude_style_client(host: str = HOST) -> anthropic.Anthropic:
    """Ollama also speaks Anthropic's Messages API, so Chapter 21 and 22 code runs unchanged."""
    # the key is required but ignored
    return anthropic.Anthropic(base_url=host, api_key="ollama")


def timed(label: str, work: Callable[[], str]) -> None:
    start = time.perf_counter()
    result = work()
    print(f"{label} ({time.perf_counter() - start:.1f} s): {result}")


def main() -> None:
    client = ollama.Client(host=HOST)
    if not is_running(client):
        print("Ollama isn't running. Install it from https://ollama.com, then run:")
        print(f"    ollama pull {MODEL}")
        return
    models = installed_models(client)
    print("Installed models:", ", ".join(models) or "none")
    if MODEL not in models:
        print(f"Download the example model first:  ollama pull {MODEL}")
        return
    timed("Answer", lambda: ask(client, "In one sentence, what is a Python generator?"))
    timed(
        "Structured",
        lambda: classify(client, "Great sound, but the strap broke.").model_dump_json(),
    )
    print("Streaming: ", end="", flush=True)
    for piece in stream(client, "Name three cities in Rajasthan."):
        print(piece, end="", flush=True)
    print()
    reply = claude_style_client().messages.create(
        model=MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": "Say hello in Hindi."}],
    )
    print(
        "Through the Anthropic SDK:",
        reply.content[0].text if reply.content[0].type == "text" else "",
    )


if __name__ == "__main__":
    main()
