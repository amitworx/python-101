import json
import shutil
from pathlib import Path

import anthropic
import httpx2
import notes_server
import pytest
from client_demo import ask, call_for_claude, tools_for_claude
from mcp import Client

FAKE_KEY = "sk-ant-" + "a1B2" * 10
pytestmark = pytest.mark.anyio  # every test here is async


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def notes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    shutil.copytree(Path(notes_server.__file__).parent / "notes", tmp_path / "notes")
    monkeypatch.setattr(notes_server, "NOTES", tmp_path / "notes")
    return tmp_path / "notes"


async def test_tools_are_listed_with_schemas(notes: Path) -> None:
    async with Client(notes_server.mcp) as client:
        tools = {t["name"]: t for t in await tools_for_claude(client)}
    assert set(tools) == {"list_notes", "search_notes", "add_note"}
    assert tools["search_notes"]["input_schema"]["required"] == ["query"]
    assert "Call this first" in tools["list_notes"]["description"]


async def test_search_and_list(notes: Path) -> None:
    async with Client(notes_server.mcp) as client:
        text, is_error = await call_for_claude(
            client, "search_notes", {"query": "functools cache"}
        )
        names, _ = await call_for_claude(client, "list_notes", {})
    assert not is_error
    assert json.loads(text)["result"][0]["note"] == "decorators"
    assert json.loads(names)["result"] == ["async", "decorators", "generators"]


async def test_add_note_validates_and_never_overwrites(notes: Path) -> None:
    async with Client(notes_server.mcp) as client:
        ok, _ = await call_for_claude(
            client, "add_note", {"name": "typing", "text": "Use type hints."}
        )
        again, again_error = await call_for_claude(
            client, "add_note", {"name": "typing", "text": "x"}
        )
        bad, bad_error = await call_for_claude(
            client, "add_note", {"name": "../../etc", "text": "x"}
        )
    assert ok.startswith('{"result": "Saved note')
    assert (notes / "typing.md").read_text(encoding="utf-8") == "Use type hints.\n"
    assert again_error and "already exists" in again
    assert bad_error and "Invalid note name" in bad
    assert not (notes.parent.parent / "etc.md").exists()


async def test_resource_and_prompt(notes: Path) -> None:
    async with Client(notes_server.mcp) as client:
        resource = await client.read_resource("notes://generators")
        prompt = await client.get_prompt("quiz", {"topic": "decorators"})
    assert resource.contents[0].text.startswith("# Generators")
    assert "search_notes" in prompt.messages[0].content.text


async def test_claude_uses_mcp_tools(notes: Path) -> None:
    replies = [
        {
            "content": [
                {
                    "type": "tool_use",
                    "id": "t1",
                    "name": "search_notes",
                    "input": {"query": "lazy"},
                }
            ],
            "stop_reason": "tool_use",
        },
        {
            "content": [
                {"type": "text", "text": "Your notes say generators are lazy."}
            ],
            "stop_reason": "end_turn",
        },
    ]
    requests: list[dict] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        body = {
            "id": "m",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 10},
        } | replies[len(requests) - 1]
        return httpx2.Response(200, json=body)

    claude = anthropic.AsyncAnthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultAsyncHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    async with Client(notes_server.mcp) as client:
        answer = await ask(claude, client, "What about generators?")
    assert answer == "Your notes say generators are lazy."
    assert {t["name"] for t in requests[0]["tools"]} == {
        "list_notes",
        "search_notes",
        "add_note",
    }
    result = requests[1]["messages"][-1]["content"][0]
    assert result["tool_use_id"] == "t1" and "one value at a time" in result["content"]
