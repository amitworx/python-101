"""Chapter 23.4: retrieval-augmented generation: search first, then answer from what was found.

Run it (works without an API key; set ANTHROPIC_API_KEY to answer with Claude):
    uv run chapters/ch23-embeddings-and-rag/04-rag-end-to-end/rag.py
"""

import html
import os
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

sys.path.insert(0, str(Path(__file__).parent.parent / "03-vector-search"))
from vector_store import HANDBOOK, HashingEmbedder, Hit, VectorStore, load_folder  # noqa: E402

MODEL = "claude-opus-5-5"
NOT_FOUND = "I couldn't find that in the sources."

SYSTEM = f"""You answer students' questions about the Asha Learning Centre using only the
numbered sources provided. Rules:
- Use only facts stated in the sources. Don't add outside knowledge or guesses.
- After each sentence, cite the source numbers it relies on, like [1] or [2][3].
- If the sources don't contain the answer, reply exactly: {NOT_FOUND}
- Be brief: two or three sentences."""

Generate = Callable[[str, str], str]  # (system prompt, user prompt) -> answer text


def build_prompt(question: str, hits: list[Hit]) -> str:
    sources = "\n".join(
        f'<source id="{n}" title="{html.escape(h.chunk.source)} | {html.escape(h.chunk.heading)}">\n'
        f"{html.escape(h.chunk.text, quote=False)}\n</source>"
        for n, h in enumerate(hits, start=1)
    )
    return f"<sources>\n{sources}\n</sources>\n\n<question>{html.escape(question, quote=False)}</question>"


def cited_numbers(text: str) -> list[int]:
    """The source numbers an answer cites, in order of first appearance."""
    return list(dict.fromkeys(int(n) for n in re.findall(r"\[(\d+)\]", text)))


@dataclass
class Answer:
    text: str
    sources: list[Hit] = field(default_factory=list)

    @property
    def cited(self) -> list[Hit]:
        """Only the sources the answer actually cites (ignoring made-up numbers)."""
        return [
            self.sources[n - 1]
            for n in cited_numbers(self.text)
            if 1 <= n <= len(self.sources)
        ]

    def __str__(self) -> str:
        lines = [self.text]
        for n in cited_numbers(self.text):
            if 1 <= n <= len(self.sources):
                c = self.sources[n - 1].chunk
                lines.append(f"  [{n}] {c.source} | {c.heading}")
        return "\n".join(lines)


@dataclass
class RagPipeline:
    store: VectorStore
    generate: Generate
    k: int = 4
    min_score: float = 0.1  # below this, a 'hit' is probably unrelated
    system: str = SYSTEM

    def ask(self, question: str) -> Answer:
        hits = self.store.search(question, k=self.k, min_score=self.min_score)
        if not hits:
            return Answer(NOT_FOUND)  # nothing relevant: don't pay for a model call
        return Answer(self.generate(self.system, build_prompt(question, hits)), hits)


def claude_generate(client: anthropic.Anthropic) -> Generate:
    def generate(system: str, prompt: str) -> str:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in response.content if b.type == "text").strip()

    return generate


def offline_generate(system: str, prompt: str) -> str:
    """A stand-in with no intelligence at all: it quotes the first sentence of source 1."""
    first = re.search(
        r'<source id="1"[^>]*>\n(.*?)(?<=[.!?])\s', prompt, flags=re.DOTALL
    )
    return f"{html.unescape(first.group(1))} [1]" if first else NOT_FOUND


def main() -> None:
    store = VectorStore(HashingEmbedder())
    store.add(load_folder(HANDBOOK, max_chars=300))
    online = bool(os.environ.get("ANTHROPIC_API_KEY"))
    rag = RagPipeline(
        store, claude_generate(anthropic.Anthropic()) if online else offline_generate
    )
    print(f"Answering with {'Claude' if online else 'the offline stand-in'}\n")

    question = "Can I get a refund after two weeks?"
    hits = store.search(question, k=2)
    print("The prompt the model receives (2 sources shown):")
    print(build_prompt(question, hits))
    print()
    for question in [
        "Can I get a refund after two weeks?",
        "Do I need a graphics card?",
        "Do you teach Java?",
    ]:
        print(f"Q: {question}")
        print(f"A: {rag.ask(question)}\n")


if __name__ == "__main__":
    main()
