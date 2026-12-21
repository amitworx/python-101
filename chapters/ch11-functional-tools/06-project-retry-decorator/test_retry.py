import logging
import random

import pytest
from retry import FlakyService, PermanentError, RetryPolicy, TemporaryError, retry


def make_policy(**kwargs):
    slept = []
    policy = RetryPolicy(sleep=slept.append, rng=random.Random(0), jitter=0, **kwargs)
    return policy, slept


def test_succeeds_after_temporary_failures():
    policy, slept = make_policy(attempts=4, base_delay=1)
    service = FlakyService(failures=3)
    assert retry(policy)(service.fetch)("x") == "data for x"
    assert service.calls == 4
    assert slept == [1, 2, 4]


def test_gives_up_and_reraises(caplog):
    policy, slept = make_policy(attempts=3)
    service = FlakyService(failures=5)
    with (
        caplog.at_level(logging.WARNING),
        pytest.raises(TemporaryError, match="call 3"),
    ):
        retry(policy)(service.fetch)("x")
    assert service.calls == 3 and len(slept) == 2
    assert "failed after 3 attempts" in caplog.text


def test_permanent_errors_are_not_retried():
    policy, slept = make_policy()
    service = FlakyService(failures=1, error=PermanentError)
    with pytest.raises(PermanentError):
        retry(policy)(service.fetch)("x")
    assert service.calls == 1 and slept == []


def test_delay_is_capped_and_jittered():
    policy = RetryPolicy(base_delay=1, max_delay=10, jitter=0.1, rng=random.Random(5))
    delays = [policy.delay(n) for n in range(1, 10)]
    assert all(0.9 <= d <= 11 for d in delays)
    assert max(delays) <= 11 and delays[-1] >= 9


def test_wraps_keeps_name():
    @retry()
    def get_weather():
        """Docs."""

    assert get_weather.__name__ == "get_weather" and get_weather.__doc__ == "Docs."
