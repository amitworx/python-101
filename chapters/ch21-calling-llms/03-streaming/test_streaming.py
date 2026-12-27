import asyncio
import json

import anthropic
import httpx2
import openai
from streaming import fake_stream, stream_claude, stream_claude_async, stream_openai

FAKE_ANTHROPIC_KEY = "sk-ant-" + "a1B2" * 10


def sse(events: list[tuple[str, dict]]) -> bytes:
    """Server-sent events: 'event: name' and 'data: json' lines, separated by blank lines."""
    return "".join(
        f"event: {name}\ndata: {json.dumps(data)}\n\n" for name, data in events
    ).encode()


CLAUDE_EVENTS = [
    (
        "message_start",
        {
            "type": "message_start",
            "message": {
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "model": "claude-opus-5-6",
                "content": [],
                "stop_reason": None,
                "stop_sequence": None,
                "usage": {"input_tokens": 10, "output_tokens": 1},
            },
        },
    ),
    (
        "content_block_start",
        {
            "type": "content_block_start",
            "index": 0,
            "content_block": {"type": "text", "text": ""},
        },
    ),
    (
        "content_block_delta",
        {
            "type": "content_block_delta",
            "index": 0,
            "delta": {"type": "text_delta", "text": "Hello"},
        },
    ),
    (
        "content_block_delta",
        {
            "type": "content_block_delta",
            "index": 0,
            "delta": {"type": "text_delta", "text": ", world"},
        },
    ),
    ("content_block_stop", {"type": "content_block_stop", "index": 0}),
    (
        "message_delta",
        {
            "type": "message_delta",
            "delta": {"stop_reason": "end_turn", "stop_sequence": None},
            "usage": {"output_tokens": 4},
        },
    ),
    ("message_stop", {"type": "message_stop"}),
]


def claude_handler(request: httpx2.Request) -> httpx2.Response:
    assert json.loads(request.content)["stream"] is True
    return httpx2.Response(
        200, headers={"content-type": "text/event-stream"}, content=sse(CLAUDE_EVENTS)
    )


def test_stream_claude() -> None:
    client = anthropic.Anthropic(
        api_key=FAKE_ANTHROPIC_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(claude_handler)
        ),
    )
    pieces: list[str] = []
    text, tokens = stream_claude(client, "hi", pieces.append)
    assert pieces == ["Hello", ", world"]
    assert text == "Hello, world"
    assert tokens == 4


def test_stream_claude_async() -> None:
    client = anthropic.AsyncAnthropic(
        api_key=FAKE_ANTHROPIC_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultAsyncHttpxClient(
            transport=httpx2.MockTransport(claude_handler)
        ),
    )
    assert asyncio.run(stream_claude_async(client, "hi")) == "Hello, world"


def test_stream_openai() -> None:
    events = [
        (
            "response.output_text.delta",
            {
                "type": "response.output_text.delta",
                "delta": "Hi",
                "item_id": "m1",
                "output_index": 0,
                "content_index": 0,
                "sequence_number": 1,
                "logprobs": [],
            },
        ),
        (
            "response.output_text.delta",
            {
                "type": "response.output_text.delta",
                "delta": " there",
                "item_id": "m1",
                "output_index": 0,
                "content_index": 0,
                "sequence_number": 2,
                "logprobs": [],
            },
        ),
        (
            "response.completed",
            {
                "type": "response.completed",
                "sequence_number": 3,
                "response": {
                    "id": "r1",
                    "object": "response",
                    "created_at": 0,
                    "model": "gpt-6.3-astra",
                    "status": "completed",
                    "output": [],
                    "parallel_tool_calls": True,
                    "tool_choice": "auto",
                    "tools": [],
                },
            },
        ),
    ]

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(
            200, headers={"content-type": "text/event-stream"}, content=sse(events)
        )

    client = openai.OpenAI(
        api_key="sk-" + "c3D4" * 10,
        base_url="https://api.openai.com/v1",
        max_retries=0,
        http_client=openai.DefaultHttpx2Client(transport=httpx2.MockTransport(handler)),
    )
    pieces: list[str] = []
    assert stream_openai(client, "hi", pieces.append) == "Hi there"
    assert pieces == ["Hi", " there"]


def test_fake_stream() -> None:
    assert "".join(fake_stream("a b c", delay=0)) == "a b c "
