"""Exercise 14.5: build a changelog section from conventional commit messages."""

import re
from datetime import date

SECTIONS = {"feat": "Added", "fix": "Fixed", "perf": "Changed", "refactor": "Changed"}
PATTERN = re.compile(
    r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?: (?P<text>.+)$"
)


def changelog(version: str, commits: list[str], when: date) -> str:
    groups: dict[str, list[str]] = {}
    breaking = []
    for message in commits:
        match = PATTERN.match(message.splitlines()[0])
        if not match or match["type"] not in SECTIONS:
            continue  # docs:, chore:, test: and free-form messages are left out
        scope = f"**{match['scope']}:** " if match["scope"] else ""
        entry = f"- {scope}{match['text']}"
        groups.setdefault(SECTIONS[match["type"]], []).append(entry)
        if match["breaking"]:
            breaking.append(entry)
    lines = [f"## {version} ({when.isoformat()})"]
    if breaking:
        lines += ["", "### Breaking changes", *breaking]
    for section in ("Added", "Changed", "Fixed"):
        if section in groups:
            lines += ["", f"### {section}", *groups[section]]
    return "\n".join(lines)


if __name__ == "__main__":
    print(
        changelog(
            "1.1.0",
            [
                "feat(cli): add `todo stats`",
                "fix: keep tags sorted",
                "docs: improve README",
                "feat!: store tasks in SQLite",
            ],
            date(2027, 2, 1),
        )
    )
