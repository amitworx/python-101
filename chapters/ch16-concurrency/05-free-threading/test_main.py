import sysconfig

import pytest
from main import build_info, busy_sum, speedup

FREE_THREADED = bool(sysconfig.get_config_var("Py_GIL_DISABLED"))


def test_build_info():
    info = build_info()
    assert info["free-threaded build"] is FREE_THREADED
    if not FREE_THREADED:
        assert info["GIL enabled now"] is True


def test_busy_sum():
    assert busy_sum(10) == sum(i * i % 7 for i in range(10))


@pytest.mark.skipif(not FREE_THREADED, reason="needs the free-threaded build (3.14t)")
def test_threads_run_in_parallel_without_gil():
    sequential, threaded = speedup(workers=2, n=500_000)
    assert threaded < sequential * 0.8
