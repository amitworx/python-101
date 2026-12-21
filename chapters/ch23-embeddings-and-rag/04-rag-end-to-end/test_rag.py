import json

import anthropic
import httpx2
from rag import (
    HANDBOOK,
    NOT_FOUND,
    SYSTEM,
    Answer,
    HashingEmbedder,
    RagPipeline,
    VectorStore,
    build_prompt,
    cited_numbers,
    claude_generate,
    load_folder,
    offline_generate,
)

FAKE_KEY = "sk-ant-" + "a1B2" * 10


def handbook_store() -> VectorStore:
    store = VectorStore(HashingEmbedder())
    store.add(load_folder(HANDBOOK, max_chars=300))
    return store


def test_cited_numbers() -> None:
    assert cited_numbers("Yes [2]. Also [1][2] and [10].") == [2, 1, 10]
    assert cited_numbers("No citations.") == []


def test_build_prompt_numbers_and_escapes_sources() -> None:
    store = handbook_store()
    prompt = build_prompt("Is <b>this</b> ok?", store.search("refund", k=2))
    assert prompt.count("<source id=") == 2 and '<source id="2"' in prompt
    assert "<question>Is &lt;b&gt;this&lt;/b&gt; ok?</question>" in prompt


def test_answer_keeps_only_real_citations() -> None:
    hits = handbook_store().search("refund", k=2)
    answer = Answer("Half the fee [2]. Made up [7].", hits)
    assert answer.cited == [hits[1]]
    assert str(answer).splitlines()[1].startswith("  [2] 01-fees-and-refunds.md")


def test_pipeline_skips_the_model_when_nothing_is_relevant() -> None:
    calls = []
    rag = RagPipeline(
        handbook_store(), lambda s, p: calls.append(p) or "x", min_score=0.99
    )
    assert rag.ask("refund?").text == NOT_FOUND
    assert calls == []


def test_pipeline_passes_sources_to_the_model() -> None:
    seen = {}

    def generate(system: str, prompt: str) -> str:
        seen.update(system=system, prompt=prompt)
        return "You get half back [1]."

    answer = RagPipeline(handbook_store(), generate, k=3).ask("Refund after two weeks?")
    assert seen["system"] == SYSTEM and seen["prompt"].count("<source id=") == 3
    assert answer.cited[0].chunk.heading.endswith("Refunds")


def test_offline_generate_quotes_source_one() -> None:
    prompt = '<sources>\n<source id="1" title="t">\nFirst sentence &amp; more. Second.\n</source>'
    assert offline_generate(SYSTEM, prompt) == "First sentence & more. [1]"
    assert offline_generate(SYSTEM, "no sources") == NOT_FOUND


def test_claude_generate_sends_system_and_prompt() -> None:
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        return httpx2.Response(
            200,
            json={
                "id": "m",
                "type": "message",
                "role": "assistant",
                "model": "claude-opus-5-5",
                "content": [{"type": "text", "text": " Half the fees [1]. "}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 300, "output_tokens": 9},
            },
        )

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    assert (
        claude_generate(client)(SYSTEM, "<sources>...</sources>")
        == "Half the fees [1]."
    )
    assert seen["system"] == SYSTEM and "cite" in seen["system"]
