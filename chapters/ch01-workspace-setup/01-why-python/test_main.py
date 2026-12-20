from main import top_words


def test_top_word_is_python():
    assert top_words("Python is fun. Python is easy.", 1) == [("python", 2)]


def test_ignores_case_and_punctuation():
    assert top_words("AI, ai. Ai", 1) == [("ai", 3)]
