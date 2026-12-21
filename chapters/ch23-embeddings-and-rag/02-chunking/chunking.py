"""Chapter 23.2: chunking: cutting documents into pieces small enough to search and quote.

Run it:
    uv run chapters/ch23-embeddings-and-rag/02-chunking/chunking.py
"""

import re
from dataclasses import dataclass
from pathlib import Path

HANDBOOK = Path(__file__).parent.parent / "data" / "handbook"


@dataclass(frozen=True)
class Chunk:
    source: str  # file name, or "file.pdf, page 3"
    heading: str  # where in the document: "Fees and refunds > Refunds"
    text: str

    @property
    def for_embedding(self) -> str:
        """The heading travels with the text: 'It costs ₹300' means little on its own."""
        return f"{self.heading}\n{self.text}" if self.heading else self.text


def fixed_size(text: str, size: int) -> list[str]:
    """The naive way: every `size` characters, wherever that falls."""
    return [text[i : i + size] for i in range(0, len(text), size)]


def split_sentences(text: str) -> list[str]:
    """Split after . ! or ? followed by a space and a capital letter or digit."""
    text = " ".join(text.split())
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9₹])", text) if s]


def pack_sentences(text: str, max_chars: int = 500, overlap: int = 1) -> list[str]:
    """Group whole sentences into pieces of at most max_chars (unless one sentence is longer).
    Each piece starts with the last `overlap` sentences of the one before, so an idea that
    spans the boundary appears whole in at least one piece."""
    sentences = split_sentences(text)
    pieces: list[list[str]] = []
    current: list[str] = []
    for sentence in sentences:
        if current and len(" ".join([*current, sentence])) > max_chars:
            pieces.append(current)
            current = current[-overlap:] if overlap else []
            if len(" ".join([*current, sentence])) > max_chars:
                current = []  # the overlap itself would overflow: start clean
        current.append(sentence)
    if current:
        pieces.append(current)
    return [" ".join(piece) for piece in pieces]


def chunk_markdown(text: str, source: str, max_chars: int = 500) -> list[Chunk]:
    """Split at headings first (the author's own structure), then by size within a section."""
    chunks: list[Chunk] = []
    path: list[str] = []
    body: list[str] = []

    def flush() -> None:
        section = "\n".join(body).strip()
        if section:
            for piece in pack_sentences(section, max_chars):
                chunks.append(Chunk(source, " > ".join(path), piece))
        body.clear()

    for line in text.splitlines():
        if match := re.match(r"(#{1,6})\s+(.*)", line):
            flush()
            level = len(match.group(1))
            path[level - 1 :] = [match.group(2).strip()]
        else:
            body.append(line)
    flush()
    return chunks


def load_folder(folder: Path, max_chars: int = 500) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(folder.glob("*.md")):
        chunks += chunk_markdown(path.read_text(encoding="utf-8"), path.name, max_chars)
    return chunks


def main() -> None:
    refunds = (HANDBOOK / "01-fees-and-refunds.md").read_text(encoding="utf-8")
    print("Fixed-size pieces of 120 characters cut words and sentences in half:")
    for piece in fixed_size(refunds.split("## Refunds")[1].strip(), 120)[:3]:
        print(f"  |{piece.replace(chr(10), ' ')}|")

    chunks = load_folder(HANDBOOK, max_chars=300)
    print(f"\nThe handbook: {len(chunks)} chunks of at most 300 characters")
    for chunk in chunks:
        if chunk.heading.endswith("Refunds"):
            print(f"  [{chunk.source} | {chunk.heading}] ({len(chunk.text)} chars)")
            print(f"    {chunk.text}")
    sizes = [len(c.text) for c in chunks]
    print(
        f"\nSizes: smallest {min(sizes)}, largest {max(sizes)}, average {sum(sizes) / len(sizes):.0f}"
    )


if __name__ == "__main__":
    main()
