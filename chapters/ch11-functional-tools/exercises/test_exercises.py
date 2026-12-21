from ex1_running_average import running_average
from ex2_batches import read_in_batches
from ex3_memoize import memoize, ways_to_climb
from ex4_stopwatch import Stopwatch
from ex5_retry_after import PolitePolicy, RateLimited, polite_retry


def test_running_average():
    assert list(running_average([2, 4, 9])) == [2.0, 3.0, 5.0]
    assert list(running_average([])) == []


def test_batches(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text("a\nb\n\nc\nd\ne\n", encoding="utf-8")
    assert list(read_in_batches(f, 2)) == [["a", "b"], ["c", "d"], ["e"]]


def test_memoize():
    assert ways_to_climb(10) == 89
    assert ways_to_climb(40) == 165580141 and ways_to_climb.hits > 0

    @memoize
    def double(x):
        return x * 2

    double(2)
    double(2)
    assert double.hits == 1 and double.cache == {(2,): 4}


def test_stopwatch_both_ways():
    ticks = iter([0.0, 0.5, 1.0, 1.25])
    lines = []
    sw = Stopwatch("t", clock=lambda: next(ticks), out=lines.append)
    with sw:
        pass

    @sw
    def f():
        return 1

    assert f() == 1
    assert sw.laps == [0.5, 0.25] and lines == ["t: 500.0 ms", "t: 250.0 ms"]


def test_retry_after():
    outcomes = iter([RateLimited("x", retry_after=7), RateLimited("y"), "done"])

    def api():
        value = next(outcomes)
        if isinstance(value, Exception):
            raise value
        return value

    waits = []
    policy = PolitePolicy(base_delay=1, jitter=0, sleep=waits.append)
    assert polite_retry(policy)(api)() == "done"
    assert waits == [7.0, 2]
