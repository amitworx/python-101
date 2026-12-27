"""The SDK classes are tested against fake HTTP servers: real SDK code, no network, no cost."""

import json

import anthropic
import httpx2
import openai
from chat_models import ClaudeChat, Conversation, EchoChat, OpenAIChat

FAKE_ANTHROPIC_KEY = "sk-ant-" + "a1B2" * 10
FAKE_OPENAI_KEY = "sk-" + "c3D4" * 10


def claude_with(handler) -> ClaudeChat:  # type: ignore[no-untyped-def]
    client = anthropic.Anthropic(
        api_key=FAKE_ANTHROPIC_KEY,
        base_url="https://api.anthropic.com",  # ignore any ANTHROPIC_BASE_URL on this machine
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    return ClaudeChat(client)


def openai_with(handler) -> OpenAIChat:  # type: ignore[no-untyped-def]
    client = openai.OpenAI(
        api_key=FAKE_OPENAI_KEY,
        base_url="https://api.openai.com/v1",
        max_retries=0,
        http_client=openai.DefaultHttpx2Client(transport=httpx2.MockTransport(handler)),
    )
    return OpenAIChat(client)


def test_claude_request_and_reply() -> None:
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(
            json.loads(request.content),
            auth=request.headers.get("x-api-key") or request.headers["authorization"],
        )
        return httpx2.Response(
            200,
            json={
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "model": "claude-opus-5-6",
                "content": [
                    {"type": "text", "text": "Hello, "},
                    {"type": "text", "text": "Asha!"},
                ],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 20, "output_tokens": 5},
            },
        )

    reply = claude_with(handler).send(
        [{"role": "user", "content": "Hi, I'm Asha"}], system="Be warm."
    )
    assert reply.text == "Hello, Asha!"
    assert (reply.input_tokens, reply.output_tokens, reply.stop_reason) == (
        20,
        5,
        "end_turn",
    )
    assert seen["system"] == "Be warm."
    assert seen["model"] == "claude-opus-5-6"
    assert FAKE_ANTHROPIC_KEY in seen["auth"]  # sent as a header, never in the body


def test_claude_without_system_sends_none() -> None:
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        return httpx2.Response(
            200,
            json={
                "id": "m",
                "type": "message",
                "role": "assistant",
                "model": "claude-opus-5-6",
                "content": [],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 0},
            },
        )

    claude_with(handler).send([{"role": "user", "content": "x"}])
    assert "system" not in seen


def test_openai_request_and_reply() -> None:
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content), path=request.url.path)
        return httpx2.Response(
            200,
            json={
                "id": "resp_1",
                "object": "response",
                "created_at": 0,
                "model": "gpt-6.3-astra",
                "status": "completed",
                "output": [
                    {
                        "type": "message",
                        "id": "m1",
                        "role": "assistant",
                        "status": "completed",
                        "content": [
                            {
                                "type": "output_text",
                                "text": "Hi Asha!",
                                "annotations": [],
                            }
                        ],
                    }
                ],
                "usage": {
                    "input_tokens": 15,
                    "output_tokens": 3,
                    "total_tokens": 18,
                    "input_tokens_details": {"cached_tokens": 0},
                    "output_tokens_details": {"reasoning_tokens": 0},
                },
                "parallel_tool_calls": True,
                "tool_choice": "auto",
                "tools": [],
            },
        )

    reply = openai_with(handler).send(
        [{"role": "user", "content": "Hi, I'm Asha"}], system="Be warm."
    )
    assert reply.text == "Hi Asha!"
    assert (reply.input_tokens, reply.output_tokens) == (15, 3)
    assert seen["path"] == "/v1/responses"
    assert seen["instructions"] == "Be warm."
    assert seen["input"] == [{"role": "user", "content": "Hi, I'm Asha"}]


def test_conversation_sends_whole_history() -> None:
    echo = EchoChat()
    chat = Conversation(echo, system="s")
    chat.ask("one")
    chat.ask("two")
    assert [m["content"] for m in echo.calls[1]] == ["one", "Echo: one", "two"]
    assert len(chat.history) == 4
