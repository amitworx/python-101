import time

from main import (
    count_primes,
    fake_download,
    race,
    run_processes,
    run_sequential,
    run_threads,
)


def test_count_primes():
    assert count_primes(30) == 10


def test_threads_speed_up_waiting():
    start = time.perf_counter()
    assert run_threads(fake_download, list(range(8))) == list(range(8))
    assert time.perf_counter() - start < 0.2 * 8 / 2  # far less than sequential (1.6s)


def test_all_strategies_agree():
    jobs = [1000, 2000]
    expected = run_sequential(count_primes, jobs)
    assert run_threads(count_primes, jobs) == expected
    assert run_processes(count_primes, jobs) == expected


def test_lock_prevents_lost_updates():
    assert race("add_safe", threads=4, times=300) == 1200
    assert race("add_unsafe", threads=4, times=300) < 1200  # updates get lost
