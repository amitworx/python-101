import json

import anthropic
import httpx2
import pytest
from evaluate import (
    ANSWER_CASES,
    HANDBOOK,
    NOT_FOUND,
    RETRIEVAL_CASES,
    Answer,
    AnswerCase,
    HashingEmbedder,
    RagPipeline,
    RetrievalCase,
    VectorStore,
    answer_report,
    check_answer,
    judge,
    load_folder,
    offline_generate,
    rank_of,
    retrieval_report,
)

FAKE_KEY = "sk-ant-" + "a1B2" * 10


@pytest.fixture(scope="module")
def store() -> VectorStore:
    s = VectorStore(HashingEmbedder())
    s.add(load_folder(HANDBOOK, max_chars=300))
    return s


def test_retrieval_report(store: VectorStore) -> None:
    assert retrieval_report(store, RETRIEVAL_CASES, k=3) == {
        "hit rate @3": 0.9,
        "MRR": 0.9,
    }
    assert (
        rank_of(
            store, RetrievalCase("Can I get my money back if I quit?", "Refunds"), 3
        )
        is None
    )


def test_mrr_by_hand(store: VectorStore) -> None:
    # one case found first (1/1) and one never found (0): MRR = (1 + 0) / 2
    cases = [
        RetrievalCase("How do I get a refund?", "Refunds"),
        RetrievalCase("Is there parking?", "Nowhere"),
    ]
    assert retrieval_report(store, cases, k=3)["MRR"] == 0.5


def test_check_answer_rules(store: VectorStore) -> None:
    hits = store.search("refund", k=2)
    case = AnswerCase("Refund after two weeks?", ["half"])
    assert check_answer(Answer("You get half back [1].", hits), case) == []
    assert check_answer(Answer("You get half back.", hits), case) == [
        "cites no sources"
    ]
    assert check_answer(Answer("Yes [1].", hits), case) == ["doesn't mention 'half'"]
    assert check_answer(Answer(NOT_FOUND), case)[0].startswith("said 'not found'")
    java = AnswerCase("Java?", answerable=False)
    assert check_answer(Answer(NOT_FOUND), java) == []
    assert check_answer(Answer("We teach Python [1].", hits), java) != []


def test_offline_stand_in_scores_badly(store: VectorStore) -> None:
    passed, notes = answer_report(RagPipeline(store, offline_generate), ANSWER_CASES)
    assert passed == 1 and len(notes) == 5


def test_a_perfect_fake_passes_everything(store: VectorStore) -> None:
    replies = {
        "Can I get a refund after two weeks?": "Yes, half of the fees [1].",
        "How much attendance do I need for a certificate?": "At least 75% [1].",
        "Do I need a graphics card?": "No, a graphics card is not needed [1].",
        "How much does a printed certificate cost?": "₹300 extra [1].",
    }

    def fake(system: str, prompt: str) -> str:
        question = prompt.split("<question>")[1].split("</question>")[0]
        return replies.get(question, NOT_FOUND)

    assert answer_report(RagPipeline(store, fake), ANSWER_CASES) == (6, [])


def test_judge_parses_a_verdict(store: VectorStore) -> None:
    seen = {}
    verdict = {
        "faithful": False,
        "answers_question": True,
        "reason": "Claims a 100% refund.",
    }

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.update(json.loads(request.content))
        body = {
            "id": "m",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [{"type": "text", "text": json.dumps(verdict)}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 300, "output_tokens": 30},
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
    answer = Answer("Full refund any time [1].", store.search("refund", k=1))
    result = judge(client, "Refund?", answer)
    assert result.faithful is False and "100%" in result.reason
    content = seen["messages"][0]["content"]
    assert (
        "[1] You can cancel within 7 days" in content
        and "<answer>Full refund" in content
    )
