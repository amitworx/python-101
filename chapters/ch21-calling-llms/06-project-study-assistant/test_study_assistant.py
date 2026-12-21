import json
from decimal import Decimal
from pathlib import Path

import anthropic
import httpx2
from study_assistant import ClaudeModel, ScriptedModel, StudySession, Usage, run

NOTES = (Path(__file__).parent / "notes" / "generators.md").read_text(encoding="utf-8")
FAKE_KEY = "sk-ant-" + "a1B2" * 10


def test_system_prompt_contains_notes_and_rules() -> None:
    session = StudySession(ScriptedModel(), NOTES)
    assert "<notes>" in session.system and "yield from" in session.system
    assert "Answer only from the notes" in session.system


def test_history_is_kept_and_trimmed() -> None:
    model = ScriptedModel()
    session = StudySession(model, NOTES, max_turns=2)
    for q in ["one", "two", "three"]:
        session.ask(q)
    sent = model.seen[-1][1]
    assert [m["content"] for m in sent if m["role"] == "user"] == ["two", "three"]
    assert sent[0]["role"] == "user"  # trimming never starts with an assistant turn


def test_commands() -> None:
    model = ScriptedModel(["Q1... Answers: ..."])
    session = StudySession(model, NOTES)
    assert session.handle("/quiz").startswith("Q1")
    assert "3 questions" in model.seen[0][1][-1]["content"]
    session.handle("/explain yield from")
    assert "'yield from'" in model.seen[1][1][-1]["content"]
    assert "Commands" in session.handle("/nonsense")
    assert session.handle("/reset").startswith("Conversation cleared")
    assert session.history == []
    assert session.handle("/quit") is None
    assert "$" in session.handle("/cost")


def test_usage_cost_by_hand() -> None:
    usage = Usage(
        input_tokens=1_000,
        output_tokens=200,
        cache_read_tokens=3_000,
        cache_write_tokens=0,
    )
    # 1,000 x 4 + 200 x 20 + 3,000 x 0.20 = 8,600 per million
    assert usage.cost() == Decimal("0.0086")


def test_run_loop_with_scripted_input(capsys) -> None:  # type: ignore[no-untyped-def]
    lines = iter(["What does yield do?", "/cost", "/quit"])
    written: list[str] = []
    run(
        StudySession(ScriptedModel(["It pauses the function."]), NOTES),
        read=lambda _: next(lines),
        write=written.append,
    )
    assert "It pauses the function." in capsys.readouterr().out
    assert any("tokens" in w for w in written)
    assert written[-1].startswith("Bye!")


def test_claude_model_caches_the_notes() -> None:
    sent = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.update(json.loads(request.content))
        events = [
            (
                "message_start",
                {
                    "type": "message_start",
                    "message": {
                        "id": "m",
                        "type": "message",
                        "role": "assistant",
                        "model": "claude-opus-5-5",
                        "content": [],
                        "stop_reason": None,
                        "stop_sequence": None,
                        "usage": {
                            "input_tokens": 50,
                            "output_tokens": 1,
                            "cache_read_input_tokens": 1200,
                            "cache_creation_input_tokens": 0,
                        },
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
                    "delta": {"type": "text_delta", "text": "It pauses."},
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
        body = "".join(f"event: {n}\ndata: {json.dumps(d)}\n\n" for n, d in events)
        return httpx2.Response(
            200, headers={"content-type": "text/event-stream"}, content=body.encode()
        )

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    session = StudySession(ClaudeModel(client), NOTES)
    assert session.ask("What does yield do?") == "It pauses."
    assert sent["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert sent["stream"] is True
    assert session.usage.cache_read_tokens == 1200
    assert session.usage.output_tokens == 4
