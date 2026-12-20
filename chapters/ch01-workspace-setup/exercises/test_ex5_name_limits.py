"""Exercise 1.5: .title() can't know every naming convention."""

import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "greeting_main",
    Path(__file__).parents[1] / "05-project-greeting-script" / "main.py",
)
greeting_main = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(greeting_main)


@pytest.mark.xfail(reason="title() gives 'Mcdonald'; names are hard", strict=True)
def test_mcdonald():
    assert greeting_main.clean_name("mcdonald") == "McDonald"


def test_title_handles_apostrophes():
    assert greeting_main.clean_name("o'brien") == "O'Brien"
