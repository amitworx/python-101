from annotationlib import Format, get_annotations

import pytest
from main import Employee, Team, risky


def test_forward_references_resolve_on_demand():
    hints = get_annotations(Employee)
    assert hints["manager"] == Employee | None
    assert hints["team"] == Team | None


def test_bad_annotations_only_fail_when_evaluated():
    assert get_annotations(risky, format=Format.STRING) == {
        "x": "UndefinedName",
        "return": "None",
    }
    with pytest.raises(NameError):
        get_annotations(risky)
