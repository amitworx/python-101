from datetime import date

import pytest
from ex1_bump_version import bump, next_version
from ex2_no_breakpoints import main as no_breakpoints
from ex2_no_breakpoints import problems_in
from ex3_todo_stats import stats
from ex4_compatible_release import versions_for
from ex5_changelog import changelog
from py101_todo import Priority, TaskList

PYPROJECT = (
    '[project]\nname = "x"\nversion = "2.3.9"\n\n[tool.other]\nversion = "2.3.9"\n'
)


@pytest.mark.parametrize(
    ("part", "new"), [("patch", "2.3.10"), ("minor", "2.4.0"), ("major", "3.0.0")]
)
def test_bump(part, new):
    version, text = bump(PYPROJECT, part)
    assert version == new
    assert text.count(new) == 1 and text.count("2.3.9") == 1  # only [project] changed
    assert next_version("0.9.9", "minor") == "0.10.0"


def test_no_breakpoints(tmp_path, capsys):
    source = 'import pdb\n# breakpoint() in a comment is fine\nx = "breakpoint()"\nbreakpoint()\n'
    assert problems_in(source) == [(1, "import pdb"), (4, "breakpoint() call")]
    f = tmp_path / "a.py"
    f.write_text(source)
    assert no_breakpoints([str(f)]) == 1
    assert "a.py:4: remove breakpoint() call" in capsys.readouterr().out


def test_stats():
    t = TaskList()
    assert stats(t).startswith("0 open, 0 done (0% complete)")
    t.add("a", Priority.HIGH)
    t.add("b")
    t.complete(2)
    assert stats(t).splitlines() == [
        "1 open, 1 done (50% complete)",
        "  high   1",
        "  normal 0",
        "  low    0",
    ]


def test_compatible_release():
    assert versions_for("~=3.13") == ["3.13", "3.14", "3.15"]
    assert versions_for("~=3.14.2") == ["3.14"]
    assert versions_for(">=3.15") == ["3.15"]


def test_changelog():
    text = changelog(
        "1.1.0",
        ["feat(cli): add stats", "fix: sort tags", "chore: tidy", "feat!: use SQLite"],
        date(2027, 2, 1),
    )
    assert text.splitlines() == [
        "## 1.1.0 (2027-02-01)",
        "",
        "### Breaking changes",
        "- use SQLite",
        "",
        "### Added",
        "- **cli:** add stats",
        "- use SQLite",
        "",
        "### Fixed",
        "- sort tags",
    ]
