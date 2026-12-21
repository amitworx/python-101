"""Chapter 23.6 project: chat with a PDF. Ask questions; get answers with page references.

Run it (works without an API key; set ANTHROPIC_API_KEY for real answers):
    uv run chapters/ch23-embeddings-and-rag/06-project-chat-with-pdf/pdf_chat.py
    uv run .../pdf_chat.py path/to/your.pdf --rebuild
"""

import argparse
import hashlib
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path

import anthropic
from pypdf import PdfReader

HERE = Path(__file__).parent
# Reuse the code from 23.1 to 23.4, which live in neighbouring folders
for folder in ("01-embeddings", "02-chunking", "03-vector-search", "04-rag-end-to-end"):
    sys.path.insert(0, str(HERE.parent / folder))
from chunking import Chunk, pack_sentences  # noqa: E402
from rag import (  # noqa: E402
    NOT_FOUND,
    Answer,
    HashingEmbedder,
    RagPipeline,
    VectorStore,
    claude_generate,
    offline_generate,
)

SYSTEM = f"""You answer questions about a PDF document using only the numbered extracts provided.
- Use only facts stated in the extracts; never guess.
- After each sentence, cite the extract numbers it relies on, like [1] or [2][3].
- If the extracts don't contain the answer, reply exactly: {NOT_FOUND}
- Be brief and friendly."""


def read_pages(pdf: Path) -> list[tuple[int, str]]:
    """(page number, text) for every page that has text. Scanned pages have none: they'd need OCR."""
    reader = PdfReader(pdf)
    pages = [
        (n, page.extract_text() or "") for n, page in enumerate(reader.pages, start=1)
    ]
    return [(n, text) for n, text in pages if text.strip()]


def chunk_pdf(pdf: Path, max_chars: int = 400) -> list[Chunk]:
    chunks = []
    for number, text in read_pages(pdf):
        # drop page-number footers like "Page 2": they're noise for search
        lines = [
            line
            for line in text.splitlines()
            if not re.fullmatch(r"\s*Page \d+\s*", line)
        ]
        title = lines[0].strip() if lines else ""  # the first line is usually a heading
        for piece in pack_sentences(" ".join(lines[1:]), max_chars):
            chunks.append(Chunk(f"{pdf.name}, page {number}", title, piece))
    return chunks


def index_folder(pdf: Path) -> Path:
    """One cache folder per version of the file: change the PDF and it's indexed again."""
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()[:16]
    return HERE / ".index" / f"{pdf.stem}-{digest}"


def load_or_build(
    pdf: Path, rebuild: bool = False, log: Callable[[str], None] = print
) -> VectorStore:
    embedder = HashingEmbedder()
    folder = index_folder(pdf)
    if folder.exists() and not rebuild:
        log(f"Loaded the index for {pdf.name} from {folder.name}")
        return VectorStore.load(folder, embedder)
    store = VectorStore(embedder)
    store.add(chunk_pdf(pdf))
    store.save(folder)
    log(f"Indexed {pdf.name}: {len(store)} chunks")
    return store


def run(
    rag: RagPipeline,
    read: Callable[[str], str] = input,
    show: Callable[[str], None] = print,
) -> None:
    show(
        "Ask a question about the document. /sources shows the last extracts; /quit leaves."
    )
    last: Answer | None = None
    while True:
        try:
            question = read("you> ").strip()
        except EOFError:
            question = "/quit"
        if question == "/quit":
            show("Bye!")
            return
        if question == "/sources":
            for n, hit in enumerate(last.sources if last else [], start=1):
                show(
                    f"[{n}] {hit.chunk.source} (score {hit.score:.2f}): {hit.chunk.text}"
                )
            continue
        if question:
            last = rag.ask(question)
            show(f"pdf> {last.text}")
            for hit in last.cited:
                show(f"     - {hit.chunk.source}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chat with a PDF.")
    parser.add_argument(
        "pdf", nargs="?", type=Path, default=HERE / "data" / "pink-city-walks.pdf"
    )
    parser.add_argument(
        "--offline", action="store_true", help="use the offline stand-in"
    )
    parser.add_argument("--rebuild", action="store_true", help="index the PDF again")
    args = parser.parse_args(argv)

    store = load_or_build(args.pdf, args.rebuild)
    offline = args.offline or not os.environ.get("ANTHROPIC_API_KEY")
    generate = offline_generate if offline else claude_generate(anthropic.Anthropic())
    run(RagPipeline(store, generate, k=4, system=SYSTEM))


if __name__ == "__main__":
    main()
