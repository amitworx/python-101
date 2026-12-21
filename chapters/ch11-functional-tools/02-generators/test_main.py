import inspect

from main import HERE, chunks, countdown, flatten, only, parse_log, read_lines


def test_countdown_is_a_generator():
    gen = countdown(2)
    assert inspect.isgenerator(gen)
    assert list(gen) == [2, 1] and list(gen) == []


def test_pipeline():
    errors = list(only("ERROR", parse_log(read_lines(HERE / "app.log"))))
    assert [e["time"] for e in errors] == ["09:01:17", "09:03:10"]


def test_generators_are_lazy():
    calls = []

    def noisy():
        for n in range(3):
            calls.append(n)
            yield n

    gen = noisy()
    assert calls == []
    next(gen)
    assert calls == [0]


def test_chunks_and_flatten():
    assert list(chunks("abcdefg", 3)) == ["abc", "def", "g"]
    assert list(flatten([1, [2, [3]], []])) == [1, 2, 3]
