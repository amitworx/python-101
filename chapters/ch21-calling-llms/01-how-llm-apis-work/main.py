"""Chapter 21.1: what really happens when you call an LLM: an HTTP request with JSON.

This example builds the request by hand with httpx (Chapter 15) so you can see
every part. In real code, use the official SDK (21.2), which does this for you.

Run it:
    uv run chapters/ch21-calling-llms/01-how-llm-apis-work/main.py
With ANTHROPIC_API_KEY set it calls the real API; otherwise it uses a local stand-in.
"""

import json
import os
from typing import Any

import httpx

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"  # the API version the request is written for
MODEL = "claude-opus-5-5"


def build_request(
    api_key: str,
    question: str,
    *,
    system: str | None = None,
    history: list[dict[str, Any]] | None = None,
) -> httpx.Request:
    """The whole conversation goes in every request: the API remembers nothing between calls."""
    messages = [*(history or []), {"role": "user", "content": question}]
    body: dict[str, Any] = {"model": MODEL, "max_tokens": 1024, "messages": messages}
    if system:
        body["system"] = system
    headers = {
        "x-api-key": api_key,
        "anthropic-version": API_VERSION,
        "content-type": "application/json",
    }
    return httpx.Request("POST", API_URL, headers=headers, json=body)


def answer_text(response_json: dict[str, Any]) -> str:
    """The reply is a list of content blocks; join the text ones."""
    return "".join(
        block["text"] for block in response_json["content"] if block["type"] == "text"
    )


def fake_api(request: httpx.Request) -> httpx.Response:
    """A stand-in that answers like the real API, for running without a key."""
    body = json.loads(request.content)
    question = body["messages"][-1]["content"]
    return httpx.Response(
        200,
        json={
            "id": "msg_local",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [
                {"type": "text", "text": f"(stand-in reply) You asked: {question}"}
            ],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 9 + len(question) // 4, "output_tokens": 12},
        },
    )


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    transport = None if api_key else httpx.MockTransport(fake_api)
    request = build_request(
        api_key or "not-a-real-key",
        "In one sentence, what is a token?",
        system="You are a patient teacher.",
    )
    shown = {
        k: ("***" if k == "x-api-key" else v)
        for k, v in request.headers.items()
        if k.startswith(("x-", "anthropic", "content-type"))
    }
    print("POST", request.url)
    print("headers:", shown)
    print("body:", json.dumps(json.loads(request.content), indent=2))
    with httpx.Client(transport=transport, timeout=60) as client:
        response = client.send(request)
    response.raise_for_status()
    data = response.json()
    print(
        "\nstatus:",
        response.status_code,
        "| stop_reason:",
        data["stop_reason"],
        "| usage:",
        data["usage"],
    )
    print("answer:", answer_text(data))


if __name__ == "__main__":
    main()
