"""Chapter 24.2: Hugging Face Transformers: thousands of open models, called from Python.

Optional install (it brings PyTorch, a large download):
    uv add transformers torch
Run it (the first run downloads two small models, about 1 GB in all):
    uv run chapters/ch24-local-models-agents-integration/02-transformers/hf_models.py
"""

import time
from collections.abc import Callable, Sequence
from typing import Any

SENTIMENT_MODEL = (
    "distilbert/distilbert-base-uncased-finetuned-sst-2-english"  # 67M parameters
)
CHAT_MODEL = (
    "HuggingFaceTB/SmolLM2-360M-Instruct"  # 360M parameters: tiny, but it chats
)

Pipeline = Callable[..., Any]  # what transformers.pipeline() returns: a callable


def load(task: str, model: str) -> Pipeline:
    from transformers import pipeline  # imported here so the module loads without it

    return pipeline(task, model=model, device="cpu")


def label_reviews(
    classifier: Pipeline, reviews: Sequence[str]
) -> list[tuple[str, str, float]]:
    """A specialised model: one job (positive or negative), but fast and free."""
    results = classifier(list(reviews), batch_size=8)
    return [
        (review, r["label"].lower(), round(r["score"], 3))
        for review, r in zip(reviews, results, strict=True)
    ]


def chat(generator: Pipeline, question: str, *, max_new_tokens: int = 120) -> str:
    """Instruction-tuned models take chat messages; the pipeline applies the model's chat template."""
    messages = [{"role": "user", "content": question}]
    output = generator(messages, max_new_tokens=max_new_tokens, do_sample=False)
    # the messages we sent, plus the model's reply
    conversation = output[0]["generated_text"]
    return conversation[-1]["content"].strip()


def count_parameters(pipe: Pipeline) -> int:
    return sum(p.numel() for p in pipe.model.parameters())


REVIEWS = [
    "Arrived a day early and works perfectly.",
    "Stopped charging after two days. Waste of money.",
    "Great sound, but the strap broke within a week.",
]


def main() -> None:
    try:
        import transformers  # noqa: F401
    except ImportError:
        print("Install the optional libraries first:  uv add transformers torch")
        return
    start = time.perf_counter()
    classifier = load("text-classification", SENTIMENT_MODEL)
    print(
        f"Loaded {SENTIMENT_MODEL} ({count_parameters(classifier):,} parameters) in {time.perf_counter() - start:.1f} s"
    )
    for review, label, score in label_reviews(classifier, REVIEWS):
        print(f"  {label:<8} {score:.3f}  {review}")

    generator = load("text-generation", CHAT_MODEL)
    start = time.perf_counter()
    answer = chat(generator, "In one sentence, what is Python used for?")
    print(f"\n{CHAT_MODEL} ({time.perf_counter() - start:.1f} s): {answer}")


if __name__ == "__main__":
    main()
