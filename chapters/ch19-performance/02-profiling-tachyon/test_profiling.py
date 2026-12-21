import os
import re
import subprocess
import sys
from pathlib import Path

import fast_report
import pytest
import slow_report
from logdata import make_log
from profile_tracing import profile_top

HERE = Path(__file__).parent


def test_fast_and_slow_reports_agree() -> None:
    lines = make_log(5_000)
    assert fast_report.build_report(lines) == slow_report.build_report(lines)


def test_report_by_hand() -> None:
    lines = [
        '10.0.0.1 - - [21/Dec/2026:10:00:00 +0530] "GET / HTTP/1.1" 200 1000',
        '10.0.0.2 - - [21/Dec/2026:10:00:01 +0530] "GET /cart HTTP/1.1" 500 500',
        '10.0.0.1 - - [21/Dec/2026:10:00:02 +0530] "GET / HTTP/1.1" 200 2000000',
    ]
    report = fast_report.build_report(lines)
    assert report.splitlines() == [
        "requests: 3",
        "unique visitors: 2",
        "server errors: 1",
        "data sent: 2.0 MB",
        "       2  /",
        "       1  /cart",
    ]


def test_tracing_profile_names_the_slow_function() -> None:
    top = profile_top(3)
    assert "build_report" in top
    assert "ncalls" in top


@pytest.mark.skipif(
    sys.version_info < (3, 15),
    reason="the sampling profiler (Tachyon) is new in Python 3.15",
)
def test_sampling_profiler_points_at_the_list_membership_line() -> None:
    hot_line = next(
        number
        for number, text in enumerate(
            (HERE / "slow_report.py").read_text().splitlines(), start=1
        )
        if "ip not in unique_ips" in text
    )
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "profiling.sampling",
            "run",
            "-l",
            "1",
            "--no-summary",
            "slow_report.py",
        ],
        cwd=HERE,
        capture_output=True,
        text=True,
        env={**os.environ, "NO_COLOR": "1"},
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    plain = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)  # remove colour codes
    assert f"slow_report.py:{hot_line}(build_report)" in plain
