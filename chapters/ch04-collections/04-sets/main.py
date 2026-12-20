"""Chapter 4.4: sets — unique items and fast membership tests.

Run it:
    uv run chapters/ch04-collections/04-sets/main.py
"""


def unique_in_order(items: list[str]) -> list[str]:
    """Remove duplicates but keep the first-seen order."""
    seen: set[str] = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def skills_report(job: set[str], candidate: set[str]) -> dict[str, set[str]]:
    return {
        "matching": job & candidate,  # intersection
        "missing": job - candidate,  # difference
        "extra": candidate - job,
        "all": job | candidate,  # union
    }


def main() -> None:
    visitors = ["asha", "ravi", "asha", "meera", "ravi"]
    print("unique (any order):", set(visitors))
    print("unique (in order):", unique_in_order(visitors))
    print("count of unique:", len(set(visitors)))

    job = {"python", "sql", "fastapi", "docker"}
    candidate = {"python", "django", "sql", "react"}
    for name, value in skills_report(job, candidate).items():
        print(f"{name:<9}{sorted(value)}")

    empty = set()  # {} would be an empty dict, not a set
    empty.add("first")
    print(empty, "| frozenset:", frozenset({"read", "write"}))


if __name__ == "__main__":
    main()
