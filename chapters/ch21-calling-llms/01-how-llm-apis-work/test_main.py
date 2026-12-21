import json

import httpx
from main import API_VERSION, MODEL, answer_text, build_request, fake_api

FAKE_KEY = "sk-ant-" + "a1B2" * 10


def test_request_shape() -> None:
    history = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"},
    ]
    request = build_request(
        FAKE_KEY, "What did I say?", system="Be brief.", history=history
    )
    assert request.method == "POST"
    assert request.url.path == "/v1/messages"
    assert request.headers["x-api-key"] == FAKE_KEY
    assert request.headers["anthropic-version"] == API_VERSION
    body = json.loads(request.content)
    assert body["model"] == MODEL
    assert body["system"] == "Be brief."
    assert [m["role"] for m in body["messages"]] == ["user", "assistant", "user"]


def test_answer_text_joins_text_blocks_only() -> None:
    reply = {
        "content": [
            {"type": "thinking", "thinking": ""},
            {"type": "text", "text": "A token is "},
            {"type": "text", "text": "a piece of text."},
        ]
    }
    assert answer_text(reply) == "A token is a piece of text."


def test_round_trip_with_stand_in() -> None:
    with httpx.Client(transport=httpx.MockTransport(fake_api)) as client:
        data = client.send(build_request(FAKE_KEY, "hello")).json()
    assert data["stop_reason"] == "end_turn"
    assert "hello" in answer_text(data)
