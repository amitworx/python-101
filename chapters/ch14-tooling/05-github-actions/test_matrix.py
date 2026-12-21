import pytest
from matrix import versions_for


@pytest.mark.parametrize(
    ("spec", "expected"),
    [
        (">=3.14", ["3.14", "3.15"]),
        (">=3.12,<3.14", ["3.12", "3.13"]),
        ("==3.13.*", ["3.13"]),
        (">= 3.15", ["3.15"]),
    ],
)
def test_versions(spec, expected):
    assert versions_for(spec) == expected


def test_unsupported():
    with pytest.raises(ValueError):
        versions_for("~=3.14")
