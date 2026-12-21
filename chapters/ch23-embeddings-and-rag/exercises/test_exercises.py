import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import anthropic
import httpx2
import numpy as np
import pytest

HERE = Path(__file__).parent
FAKE_KEY = "sk-ant-" + "a1B2" * 10


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"ch23_{name}", HERE / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def unit(rows: list[list[float]]) -> np.ndarray:
    v = np.array(rows, dtype=float)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def test_ex1_near_duplicates() -> None:
    ex1 = load("ex1_near_duplicates")
    texts = ["refund?", "money back?", "holidays?"]
    pairs = ex1.near_duplicates(
        unit([[1, 0.1], [1, 0.2], [0, 1]]), texts, threshold=0.9
    )
    assert [(a, b) for a, b, _ in pairs] == [("refund?", "money back?")]
    assert pairs[0][2] == pytest.approx(0.9952, abs=1e-4)


def test_ex2_bm25_prefers_rare_words_and_short_documents() -> None:
    ex2 = load("ex2_bm25")
    docs = [
        "the refund policy",
        "the refund policy explains the refund and the cancellation process in much more detail",
        "the holidays",
    ]
    bm25 = ex2.BM25(docs)
    ranked = bm25.search("refund policy")
    assert [i for i, _ in ranked] == [0, 1]
    # 'the' is everywhere, so it's worth little
    assert bm25.score("the", 0) < bm25.score("refund", 0)
    assert bm25.search("parking") == []


def test_ex3_rrf_by_hand() -> None:
    ex3 = load("ex3_hybrid")
    keyword = ["a", "b", "c"]
    vector = ["c", "a", "d"]
    # a: 1/61 + 1/62, c: 1/63 + 1/61, b: 1/62, d: 1/63
    assert ex3.reciprocal_rank_fusion([keyword, vector]) == ["a", "c", "b", "d"]


def test_ex4_cache(tmp_path: Path) -> None:
    ex4 = load("ex4_embedding_cache")

    class Counting:
        dimensions = 2
        calls: list[list[str]] = []

        def embed(self, texts, kind="document"):  # type: ignore[no-untyped-def]
            self.calls.append(list(texts))
            return np.array([[len(t), 1.0] for t in texts])

    inner = Counting()
    cached = ex4.CachedEmbedder(inner, tmp_path / "cache.json")
    first = cached.embed(["aa", "b", "aa"])
    assert inner.calls == [["aa", "b"]] and first.shape == (3, 2)
    cached.embed(["b", "aa"])
    assert len(inner.calls) == 1  # all from the cache
    cached.embed(["aa"], kind="query")
    assert inner.calls[-1] == ["aa"]  # a query is a different key
    reloaded = ex4.CachedEmbedder(inner, tmp_path / "cache.json")
    assert np.array_equal(reloaded.embed(["b"]), first[1:2]) and reloaded.misses == 0


def test_ex5_rerank_ignores_invented_numbers() -> None:
    ex5 = load("ex5_rerank")
    seen = {}

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        body = {
            "id": "m",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [
                {"type": "text", "text": json.dumps({"best": [3, 9, 1, 3, 2]})}
            ],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 200, "output_tokens": 10},
        }
        return httpx2.Response(200, json=body)

    client = anthropic.Anthropic(
        api_key=FAKE_KEY,
        base_url="https://api.anthropic.com",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx2.MockTransport(handler)
        ),
    )
    assert ex5.rerank(client, "refund?", ["p1", "p2", "p3"], top=2) == [2, 0]
    assert '<passage n="3">p3</passage>' in seen["messages"][0]["content"]
