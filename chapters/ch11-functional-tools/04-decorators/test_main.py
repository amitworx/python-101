from main import REGISTRY, add, greet, rate_limit


def test_shout_keeps_metadata():
    assert greet("ravi") == "HELLO, RAVI!"
    assert greet.__name__ == "greet" and greet.__doc__ == "Say hello."


def test_log_calls(capsys):
    assert add(1, b=2) == 3
    out = capsys.readouterr().out.splitlines()
    assert out == ["→ add(1, b=2)", "← add returned 3"]


def test_rate_limit_waits_with_fake_clock():
    now = [0.0]
    slept = []

    def fake_sleep(seconds):
        slept.append(round(seconds, 3))
        now[0] += seconds

    @rate_limit(2, clock=lambda: now[0], sleep=fake_sleep)
    def f():
        return "ok"

    assert [f(), f(), f()] == ["ok"] * 3
    assert slept == [0.5, 0.5]


def test_registry():
    assert set(REGISTRY) == {"hello", "time"}
