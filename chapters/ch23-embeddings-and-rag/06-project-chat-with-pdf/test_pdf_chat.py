from pathlib import Path

import pytest
from pdf_chat import (
    HERE,
    NOT_FOUND,
    SYSTEM,
    RagPipeline,
    chunk_pdf,
    index_folder,
    load_or_build,
    read_pages,
    run,
)

PDF = HERE / "data" / "pink-city-walks.pdf"


def test_read_pages() -> None:
    pages = read_pages(PDF)
    assert [n for n, _ in pages] == [1, 2, 3]
    assert pages[1][1].startswith("Booking and cancellation")


def test_chunks_carry_page_numbers_and_titles_without_footers() -> None:
    chunks = chunk_pdf(PDF)
    assert {c.source for c in chunks} == {
        f"pink-city-walks.pdf, page {n}" for n in (1, 2, 3)
    }
    assert all("Page " not in c.text for c in chunks)
    refund = next(c for c in chunks if "50%" in c.text)
    assert refund.heading == "Booking and cancellation" and refund.source.endswith(
        "page 2"
    )


def test_index_is_built_once_then_loaded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pdf = tmp_path / "guide.pdf"
    pdf.write_bytes(PDF.read_bytes())
    monkeypatch.setattr("pdf_chat.HERE", tmp_path)
    logs: list[str] = []
    first = load_or_build(pdf, log=logs.append)
    second = load_or_build(pdf, log=logs.append)
    assert logs[0].startswith("Indexed guide.pdf") and logs[1].startswith("Loaded")
    assert second.chunks == first.chunks
    assert index_folder(pdf).parent == tmp_path / ".index"


def test_search_finds_the_right_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("pdf_chat.HERE", tmp_path)
    store = load_or_build(PDF, log=lambda s: None)
    assert store.search("What if I cancel late?")[0].chunk.source.endswith("page 2")
    assert store.search("Can I take photos in the temple?")[0].chunk.source.endswith(
        "page 3"
    )


def test_conversation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("pdf_chat.HERE", tmp_path)
    store = load_or_build(PDF, log=lambda s: None)
    seen = []

    def fake(system: str, prompt: str) -> str:
        seen.append(system)
        return "Half is refunded [1]." if "cancel" in prompt.lower() else NOT_FOUND

    lines = iter(["", "What if I cancel late?", "/sources", "/quit"])
    out: list[str] = []
    run(
        RagPipeline(store, fake, system=SYSTEM),
        read=lambda prompt: next(lines),
        show=out.append,
    )
    assert out[1] == "pdf> Half is refunded [1]."
    assert out[2].startswith("     - pink-city-walks.pdf, page")
    assert any(line.startswith("[1] pink-city-walks.pdf") for line in out)
    assert out[-1] == "Bye!" and seen == [SYSTEM]


def test_end_of_input_quits() -> None:
    out: list[str] = []

    def eof(prompt: str) -> str:
        raise EOFError

    run(RagPipeline(None, lambda s, p: ""), read=eof, show=out.append)  # type: ignore[arg-type]
    assert out[-1] == "Bye!"
