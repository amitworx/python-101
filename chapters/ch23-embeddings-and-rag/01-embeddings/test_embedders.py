import json

import httpx
import numpy as np
import pytest
from embedders import HashingEmbedder, VoyageEmbedder, cosine, normalise, words
from main import SENTENCES, similarity_table

FAKE_VOYAGE_KEY = "pa-" + "e5F6" * 10


def test_cosine_by_hand() -> None:
    assert cosine(np.array([1.0, 1.0]), np.array([2.0, 2.0])) == pytest.approx(1)
    assert cosine(np.array([1.0, 0.0]), np.array([0.0, 5.0])) == pytest.approx(0)
    assert cosine(np.array([1.0, 1.0]), np.array([1.0, 0.0])) == pytest.approx(2**-0.5)


def test_normalise_gives_unit_rows_and_leaves_zero_rows() -> None:
    out = normalise(np.array([[3.0, 4.0], [0.0, 0.0]]))
    assert out[0].tolist() == [0.6, 0.8] and out[1].tolist() == [0, 0]


def test_words_drops_stop_words() -> None:
    assert words("How do I get a Refund?") == ["get", "refund"]


def test_hashing_embedder_is_deterministic_and_unit_length() -> None:
    a, b = (
        HashingEmbedder().embed(["refund policy"]),
        HashingEmbedder().embed(["refund policy"]),
    )
    assert np.array_equal(a, b)
    assert np.linalg.norm(a[0]) == pytest.approx(1)
    assert a.shape == (1, 1024)


def test_shared_words_score_higher_than_unrelated_text() -> None:
    v = HashingEmbedder().embed(["refund", "refunds", "Sunday holiday"])
    assert v[0] @ v[1] > 0.4 > 0.1 > v[0] @ v[2]  # 0.48 and 0.07


def test_hashing_sees_spelling_not_meaning() -> None:
    v = HashingEmbedder().embed(["cheap", "inexpensive"])
    assert v[0] @ v[1] < 0.1


def test_similarity_table_shape() -> None:
    table = similarity_table(HashingEmbedder(), SENTENCES[:3])
    assert len(table.splitlines()) == 4 and "1.00" in table


def test_voyage_embedder_batches_and_orders_results() -> None:
    bodies: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        bodies.append(body)
        assert request.headers["authorization"] == f"Bearer {FAKE_VOYAGE_KEY}"
        data = [
            {"object": "embedding", "embedding": [float(len(t)), 0.0], "index": i}
            for i, t in enumerate(body["input"])
        ]
        return httpx.Response(
            200,
            json={
                "object": "list",
                "data": data[::-1],
                "model": body["model"],
                "usage": {"total_tokens": 7},
            },
        )

    embedder = VoyageEmbedder(
        FAKE_VOYAGE_KEY,
        dimensions=256,
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    texts = [f"text {i}" for i in range(130)]
    vectors = embedder.embed(texts, kind="query")
    assert [len(b["input"]) for b in bodies] == [128, 2]
    assert bodies[0]["input_type"] == "query" and bodies[0]["output_dimension"] == 256
    assert vectors.shape == (130, 2) and np.allclose(vectors[:, 0], 1)
    assert embedder.tokens_used == 14


def test_local_model_embedder_when_installed() -> None:
    pytest.importorskip("sentence_transformers")
    from embedders import LocalModelEmbedder

    embedder = LocalModelEmbedder()
    v = embedder.embed(["cheap", "inexpensive", "Sunday"])
    assert v[0] @ v[1] > v[0] @ v[2]
