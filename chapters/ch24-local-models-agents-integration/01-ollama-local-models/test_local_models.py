import json

import httpx
import ollama
import pytest
from local_models import (
    MODEL,
    ask,
    classify,
    claude_style_client,
    installed_models,
    is_running,
    stream,
)


def chat_reply(content: str, done: bool = True) -> dict:
    return {
        "model": MODEL,
        "created_at": "2026-12-21T10:00:00Z",
        "message": {"role": "assistant", "content": content},
        "done": done,
        "done_reason": "stop" if done else None,
    }


def fake_ollama(handler) -> ollama.Client:  # type: ignore[no-untyped-def]
    return ollama.Client(
        host="http://localhost:11434", transport=httpx.MockTransport(handler)
    )


def test_is_running_and_models() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200, json={"models": [{"model": "qwen3.5:4b"}, {"model": "llama3.2:3b"}]}
        )

    client = fake_ollama(handler)
    assert is_running(client)
    assert installed_models(client) == ["llama3.2:3b", "qwen3.5:4b"]


def test_not_running() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    assert not is_running(fake_ollama(handler))


def test_ask_sends_system_and_question() -> None:
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(200, json=chat_reply("A generator yields values lazily."))

    answer = ask(fake_ollama(handler), "What is a generator?", system="Be brief.")
    assert answer == "A generator yields values lazily."
    assert seen["model"] == MODEL and seen["stream"] is False
    assert [m["role"] for m in seen["messages"]] == ["system", "user"]


def test_stream_reads_newline_delimited_json() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        lines = [
            chat_reply("Jaipur, ", False),
            chat_reply("Udaipur, ", False),
            chat_reply("Jodhpur."),
        ]
        return httpx.Response(
            200, content="\n".join(json.dumps(line) for line in lines).encode()
        )

    assert (
        "".join(stream(fake_ollama(handler), "Cities?")) == "Jaipur, Udaipur, Jodhpur."
    )


def test_classify_sends_a_schema_and_validates() -> None:
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(
            200,
            json=chat_reply('{"label": "mixed", "reason": "good sound, weak strap"}'),
        )

    result = classify(fake_ollama(handler), "Great sound, but the strap broke.")
    assert result.label == "mixed"
    assert seen["format"]["properties"]["label"]["enum"] == [
        "positive",
        "negative",
        "mixed",
    ]
    assert seen["options"]["temperature"] == 0


def test_classify_rejects_bad_json() -> None:
    client = fake_ollama(
        lambda request: httpx.Response(200, json=chat_reply('{"label": "angry"}'))
    )
    with pytest.raises(ValueError, match="Bad reply"):
        classify(client, "Hmm.")


def test_claude_style_client_points_at_ollama() -> None:
    client = claude_style_client()
    assert str(client.base_url).startswith("http://localhost:11434")
