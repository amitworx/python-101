from collections import Counter

from main import SAMPLE, frequencies, main, report, words


def test_words_strip_punctuation_and_case():
    assert words("Hello, world! HELLO... 'quoted'") == [
        "hello",
        "world",
        "hello",
        "quoted",
    ]


def test_lone_punctuation_is_dropped():
    assert words("wait - what?") == ["wait", "what"]


def test_frequencies_ignore_stop_words():
    assert frequencies("the cat and the hat and the cat") == Counter(
        {"cat": 2, "hat": 1}
    )


def test_report():
    assert report(Counter({"moon": 3, "go": 1})) == "moon ### 3\ngo   # 1"
    assert report(Counter()) == "(no words)"


def test_main_on_sample(capsys):
    main(["prog", str(SAMPLE), "3"])
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("speech.txt: 68 words")
    assert out[1] == "because #### 4"
