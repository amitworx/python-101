import json
from pathlib import Path

import anthropic
import httpx2
import pytest
from agent import HERE, Agent, Workspace, WorkspaceError, make_tools

FAKE_KEY = "sk-ant-" + "a1B2" * 10


def message(content: list[dict], stop_reason: str, tokens: int = 100) -> dict:
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": tokens, "output_tokens": tokens},
    }


def call(name: str, args: dict, id_: str = "t1", tokens: int = 100) -> dict:
    return message(
        [{"type": "tool_use", "id": id_, "name": name, "input": args}],
        "tool_use",
        tokens,
    )


def done(text: str) -> dict:
    return message([{"type": "text", "text": text}], "end_turn")


def scripted(replies: list[dict], requests: list[dict]) -> anthropic.Anthropic:
    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=replies[len(requests) - 1])

    return anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )


@pytest.fixture
def ws(tmp_path: Path) -> Workspace:
    for f in (HERE / "workspace").iterdir():
        (tmp_path / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    return Workspace(tmp_path)


def test_workspace_blocks_escapes(ws: Workspace) -> None:
    assert ws.resolve("todo.md").name == "todo.md"
    for bad in ("../x", "/etc/passwd", "notes/../../x"):
        with pytest.raises(WorkspaceError):
            ws.resolve(bad)


def test_tools(ws: Workspace) -> None:
    tools = {t.name: t for t in make_tools(ws)}
    assert (
        tools["list_files"].call({"pattern": "*.md"})
        == "meeting-2026-12-18.md\ntodo.md"
    )
    assert "Ravi will update" in tools["search_files"].call({"text": "RAVI"})
    assert (
        tools["read_file"].call({"path": "todo.md", "max_chars": 7})
        == "# To do\n[... 114 more characters]"
    )


def test_agent_reads_then_answers(ws: Workspace) -> None:
    requests: list[dict] = []
    client = scripted(
        [
            call("list_files", {"pattern": "*.md"}),
            call("read_file", {"path": "meeting-2026-12-18.md"}, "t2"),
            done("Four action items: ..."),
        ],
        requests,
    )
    seen = []
    result = Agent(client, make_tools(ws), today="2026-12-21", on_step=seen.append).run(
        "Action items?"
    )
    assert result.stopped == "done" and result.answer.startswith("Four action items")
    assert [s.tool for s in result.steps] == [
        "list_files",
        "read_file",
    ] and seen == result.steps
    assert result.tokens == 600
    assert "Today is 2026-12-21" in requests[0]["system"]
    assert "Kabir" in requests[2]["messages"][-1]["content"][0]["content"]


def test_writing_needs_approval(ws: Workspace) -> None:
    replies = [
        call("write_file", {"path": "actions.md", "content": "- Ravi: setup guide"}),
        done("Not written."),
    ]
    result = Agent(scripted(replies, []), make_tools(ws)).run("Save the actions")
    assert result.steps[0].is_error and "did not approve" in result.steps[0].result
    assert not (ws.root / "actions.md").exists()

    approved = Agent(
        scripted(replies, []), make_tools(ws), approve=lambda tool, args: True
    ).run("Save")
    assert not approved.steps[0].is_error
    assert (ws.root / "actions.md").read_text(encoding="utf-8") == "- Ravi: setup guide"


def test_escape_attempts_become_errors_the_model_sees(ws: Workspace) -> None:
    requests: list[dict] = []
    replies = [
        call("read_file", {"path": "../../secrets.txt"}),
        done("I can't read that."),
    ]
    result = Agent(scripted(replies, requests), make_tools(ws)).run("Read secrets")
    result_block = requests[1]["messages"][-1]["content"][0]
    assert (
        result_block["is_error"] is True
        and "outside the workspace" in result_block["content"]
    )
    assert result.stopped == "done"


def test_limits(ws: Workspace) -> None:
    loop = [call("list_files", {}, f"t{i}") for i in range(3)]
    assert (
        Agent(scripted(loop, []), make_tools(ws), max_steps=3).run("x").stopped
        == "max_steps"
    )
    costly = [
        call("list_files", {}, "t1", tokens=600),
        call("list_files", {}, "t2", tokens=600),
    ]
    assert (
        Agent(scripted(costly, []), make_tools(ws), token_budget=2000).run("x").stopped
        == "budget"
    )
    refused = [message([], "refusal")]
    assert Agent(scripted(refused, []), make_tools(ws)).run("x").stopped == "refusal"


def test_transcript(ws: Workspace, tmp_path: Path) -> None:
    log = tmp_path / "run.jsonl"
    replies = [call("search_files", {"text": "chairs"}), done("Found it.")]
    Agent(scripted(replies, []), make_tools(ws), transcript=log).run("chairs?")
    entry = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
    assert entry["tool"] == "search_files" and "todo.md:4" in entry["result"]
