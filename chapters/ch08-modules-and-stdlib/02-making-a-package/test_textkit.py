import textkit
from textkit import clean, reading_time_minutes, slugify, word_count
from textkit.stats import WORDS_PER_MINUTE


def test_public_names():
    assert sorted(textkit.__all__) == [
        "clean",
        "reading_time_minutes",
        "slugify",
        "word_count",
    ]


def test_functions():
    assert clean("  a   b ") == "a b"
    assert slugify("A & B") == "a-b"
    assert word_count("") == 0
    assert word_count("one two  three") == 3


def test_reading_time():
    assert WORDS_PER_MINUTE == 200
    assert reading_time_minutes("") == 0
    assert reading_time_minutes("word") == 1
    assert reading_time_minutes("w " * 201) == 2
