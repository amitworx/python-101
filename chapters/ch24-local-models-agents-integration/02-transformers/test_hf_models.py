"""The logic is tested with fake pipelines; the real models only if transformers is installed
and the models can be downloaded."""

import pytest
from hf_models import REVIEWS, chat, label_reviews


def fake_classifier(texts, batch_size):  # type: ignore[no-untyped-def]
    return [
        {"label": "NEGATIVE" if "money" in t else "POSITIVE", "score": 0.98765}
        for t in texts
    ]


def test_label_reviews() -> None:
    results = label_reviews(fake_classifier, REVIEWS)
    assert [label for _, label, _ in results] == ["positive", "negative", "positive"]
    assert results[0][2] == 0.988


def test_chat_returns_the_last_message() -> None:
    seen = {}

    def fake_generator(messages, **kwargs):  # type: ignore[no-untyped-def]
        seen.update(kwargs, messages=messages)
        return [
            {
                "generated_text": [
                    *messages,
                    {"role": "assistant", "content": " Web apps and AI. "},
                ]
            }
        ]

    assert chat(fake_generator, "Uses?", max_new_tokens=50) == "Web apps and AI."
    assert seen["max_new_tokens"] == 50 and seen["do_sample"] is False
    assert seen["messages"] == [{"role": "user", "content": "Uses?"}]


def test_real_sentiment_model() -> None:
    pytest.importorskip("transformers")
    from hf_models import SENTIMENT_MODEL, load

    try:
        classifier = load("text-classification", SENTIMENT_MODEL)
    except OSError as exc:  # no internet, or Hugging Face not reachable
        pytest.skip(f"model not available: {exc}")
    labels = [label for _, label, _ in label_reviews(classifier, REVIEWS[:2])]
    assert labels == ["positive", "negative"]
