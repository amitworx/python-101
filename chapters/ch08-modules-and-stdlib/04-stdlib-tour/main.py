"""Chapter 8.4: a tour of useful standard-library modules.

Run it:
    uv run chapters/ch08-modules-and-stdlib/04-stdlib-tour/main.py
"""

import itertools
import math
import os
import platform
import random
import secrets
import statistics
import sys
import uuid
from collections import Counter, defaultdict, deque
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo


def days_until(target: date, today: date) -> int:
    return (target - today).days


def meeting_times(when_utc: datetime, zones: list[str]) -> dict[str, str]:
    return {
        zone: when_utc.astimezone(ZoneInfo(zone)).strftime("%a %H:%M") for zone in zones
    }


def roll_dice(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)  # a seeded generator gives repeatable results
    return [rng.randint(1, 6) for _ in range(n)]


def group_by_length(words: list[str]) -> dict[int, list[str]]:
    groups: defaultdict[int, list[str]] = defaultdict(list)  # no setdefault needed
    for word in words:
        groups[len(word)].append(word)
    return dict(groups)


def last_n(items: list[str], n: int) -> list[str]:
    recent: deque[str] = deque(maxlen=n)  # keeps only the newest n items
    for item in items:
        recent.append(item)
    return list(recent)


def team_pairs(names: list[str]) -> list[tuple[str, str]]:
    return list(itertools.combinations(names, 2))


def main() -> None:
    today = date(2027, 1, 15)
    print("days to New Year 2028:", days_until(date(2028, 1, 1), today))
    print("in 90 days:", today + timedelta(days=90))
    call = datetime(2027, 1, 15, 9, 30, tzinfo=ZoneInfo("UTC"))
    print(meeting_times(call, ["Asia/Kolkata", "Europe/London", "America/New_York"]))

    print("dice:", roll_dice(5, seed=42))
    print("sqrt, ceil, gcd:", math.sqrt(2), math.ceil(4.1), math.gcd(12, 18))
    marks = [72, 85, 91, 66, 85]
    print(
        "mean, median, mode, stdev:",
        statistics.mean(marks),
        statistics.median(marks),
        statistics.mode(marks),
        round(statistics.stdev(marks), 2),
    )

    print(Counter("mississippi").most_common(2))
    print(group_by_length(["ai", "ml", "data", "code", "python"]))
    print(last_n(["page1", "page2", "page3", "page4"], 2))
    print(team_pairs(["Asha", "Ravi", "Meera"]))
    print(list(itertools.batched(range(7), 3, strict=False)))
    print(list(itertools.chain([1, 2], [3], [4, 5])))

    print("secure token:", len(secrets.token_urlsafe(16)), "chars")
    print("uuid4 version:", uuid.uuid4().version)
    print("python", platform.python_version(), "on", sys.platform)
    print(
        "HOME or USERPROFILE set?",
        bool(os.environ.get("HOME") or os.environ.get("USERPROFILE")),
    )


if __name__ == "__main__":
    main()
