from chunking import (
    HANDBOOK,
    Chunk,
    chunk_markdown,
    fixed_size,
    load_folder,
    pack_sentences,
    split_sentences,
)


def test_fixed_size() -> None:
    assert fixed_size("abcdefg", 3) == ["abc", "def", "g"]


def test_split_sentences_keeps_amounts_and_decimals_together() -> None:
    text = "It costs ₹18,000. Pay in 3 parts! Python 3.14 is used. Why? Because."
    assert split_sentences(text) == [
        "It costs ₹18,000.",
        "Pay in 3 parts!",
        "Python 3.14 is used.",
        "Why?",
        "Because.",
    ]


def test_pack_sentences_respects_the_limit_and_overlaps() -> None:
    text = "One one one. Two two two. Three three. Four four four."
    pieces = pack_sentences(text, max_chars=30, overlap=1)
    assert pieces == [
        "One one one. Two two two.",
        "Two two two. Three three.",
        "Three three. Four four four.",
    ]
    assert (
        pack_sentences(text, max_chars=30, overlap=0)[1]
        == "Three three. Four four four."
    )


def test_a_sentence_longer_than_the_limit_is_kept_whole() -> None:
    assert pack_sentences("A very long sentence indeed.", max_chars=5) == [
        "A very long sentence indeed."
    ]


def test_chunk_markdown_tracks_the_heading_path() -> None:
    text = "# Guide\nIntro text.\n## Fees\nIt costs ₹300.\n### Extra\nMore.\n## Contact\nCall us."
    chunks = chunk_markdown(text, "guide.md")
    assert [(c.heading, c.text) for c in chunks] == [
        ("Guide", "Intro text."),
        ("Guide > Fees", "It costs ₹300."),
        ("Guide > Fees > Extra", "More."),
        ("Guide > Contact", "Call us."),
    ]
    assert chunks[1].for_embedding == "Guide > Fees\nIt costs ₹300."


def test_for_embedding_without_heading() -> None:
    assert Chunk("x", "", "text").for_embedding == "text"


def test_handbook_chunks() -> None:
    chunks = load_folder(HANDBOOK, max_chars=300)
    assert len(chunks) == 15
    assert all(len(c.text) <= 300 for c in chunks)
    assert {c.source for c in chunks} == {p.name for p in HANDBOOK.glob("*.md")}
    assert any("75%" in c.text and c.heading.endswith("Certificates") for c in chunks)
