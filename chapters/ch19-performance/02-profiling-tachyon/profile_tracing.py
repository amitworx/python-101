"""Chapter 19.2: profile the slow report with the deterministic (tracing) profiler.

cProfile records every function call. It works on every Python version; on 3.15
it is also available as profiling.tracing.

Run it:
    uv run chapters/ch19-performance/02-profiling-tachyon/profile_tracing.py
"""

import cProfile
import io
import pstats

import slow_report
from logdata import make_log


def profile_top(limit: int = 6) -> str:
    lines = make_log(20_000)
    profiler = cProfile.Profile()
    profiler.enable()
    slow_report.build_report(lines)
    profiler.disable()
    out = io.StringIO()
    stats = pstats.Stats(profiler, stream=out).strip_dirs().sort_stats("tottime")
    stats.print_stats(limit)
    return out.getvalue()


if __name__ == "__main__":
    print(profile_top())
