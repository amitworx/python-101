import subprocess
import sys
from pathlib import Path

import pytest
from main import import_facts

HERE = Path(__file__).parent


def test_import_facts():
    facts = import_facts()
    assert facts["helpers says"] == "HELLO!"
    assert facts["helpers.__name__"] == "helpers"
    assert facts["P is Path"] == "Path"


def test_module_code_runs_once_per_process():
    code = "import helpers, helpers, helpers"
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True
    ).stdout
    assert out.count("being imported") == 1


@pytest.mark.skipif(sys.version_info < (3, 15), reason="lazy imports are new in 3.15")
def test_lazy_import_loads_on_first_use():
    result = subprocess.run(
        [sys.executable, "lazy_315.py"], cwd=HERE, capture_output=True, text=True
    )
    assert result.stdout.splitlines() == [
        "loaded before use? False",
        "using it: Error",
        "loaded after use? True",
    ]
