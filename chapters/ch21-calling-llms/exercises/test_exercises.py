import asyncio
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import anthropic
import httpx2
import pytest

HERE = Path(__file__).parent
FAKE_KEY = "sk-ant-" + "a1B2" * 10


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch21_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def reply(text: str) -> dict:
    return {
        "id": "m",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": [{"type": "text", "text": text}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 5, "output_tokens": 2},
    }


def test_ex1_tokens() -> None:
    ex1 = load("ex1_count_tokens")
    assert ex1.rough_tokens("abcdefgh") == 2
    assert ex1.rough_tokens("") == 1

    def handler(request: httpx2.Request) -> httpx2.Response:
        assert request.url.path == "/v1/messages/count_tokens"
        return httpx2.Response(200, json={"input_tokens": 14})

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    assert ex1.exact_tokens(client, "How many tokens is this?") == 14


def test_ex2_concurrent_translation_keeps_order() -> None:
    ex2 = load("ex2_translate_many")
    active = 0
    peak = 0

    async def handler(request: httpx2.Request) -> httpx2.Response:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        active -= 1
        text = json.loads(request.content)["messages"][0]["content"]
        return httpx2.Response(200, json=reply(text.upper()))

    client = anthropic.AsyncAnthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultAsyncHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    texts = [f"line {i}" for i in range(10)]
    assert asyncio.run(ex2.translate_all(client, texts, "Hindi", limit=3)) == [
        t.upper() for t in texts
    ]
    assert peak <= 3


def test_ex3_classifier_checks_and_retries() -> None:
    ex3 = load("ex3_classifier")
    answers = iter(
        ["Billing.", "I think it is about shipping", "delivery", "???", "???"]
    )
    ask = lambda prompt: next(answers)  # noqa: E731
    assert ex3.classify(ask, "I was charged twice") == "billing"
    assert ex3.classify(ask, "Where is my parcel?") == "delivery"  # second try succeeds
    assert ex3.classify(ask, "asdf") == "other"  # gives up safely


def test_ex4_save_and_load(tmp_path: Path) -> None:
    ex4 = load("ex4_save_conversation")
    conv = ex4.SavedConversation(
        "claude-opus-5-5",
        "Be kind.",
        [
            {"role": "user", "content": "नमस्ते"},
            {"role": "assistant", "content": "Hello!"},
        ],
    )
    conv.save(tmp_path / "c.json")
    loaded = ex4.SavedConversation.load(tmp_path / "c.json")
    assert loaded.messages == conv.messages
    # readable, not \\u escapes
    assert "नमस्ते" in (tmp_path / "c.json").read_text(encoding="utf-8")
    (tmp_path / "bad.json").write_text(
        json.dumps(
            {
                "model": "m",
                "system": "",
                "messages": [{"role": "assistant", "content": "x"}],
                "saved_at": "",
            }
        )
    )
    with pytest.raises(ValueError):
        ex4.SavedConversation.load(tmp_path / "bad.json")


def test_ex5_compare() -> None:
    ex5 = load("ex5_compare_models")
    ticks = iter([0.0, 1.0, 1.0, 1.5, 2.0, 3.0, 3.0, 3.5])
    models = {"big": lambda p: (p.upper(), 10), "small": lambda p: (p, 4)}
    results = ex5.compare(models, ["a", "b"], clock=lambda: next(ticks))
    assert [r.seconds for r in results] == [1.0, 0.5, 1.0, 0.5]
    text = ex5.table(results)
    assert "big" in text and "1.00" in text and "10.0" in text
