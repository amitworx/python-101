import pytest
from main import mask_card, normalise_whitespace, parse_key_value, slugify


def test_normalise_whitespace():
    assert normalise_whitespace("  a\t b \n\n c ") == "a b c"


@pytest.mark.parametrize(
    ("title", "slug"),
    [
        ("Hello, World! 2027", "hello-world-2027"),
        ("  Python 101: From Zero to AI!", "python-101-from-zero-to-ai"),
    ],
)
def test_slugify(title, slug):
    assert slugify(title) == slug


def test_mask_card():
    assert mask_card("4111-1111-1111-1234") == "************1234"


def test_parse_key_value():
    assert parse_key_value("Name = Amit = Sharma") == ("name", "Amit = Sharma")
    with pytest.raises(ValueError):
        parse_key_value("no equals here")


def test_casefold_beats_lower_for_comparisons():
    assert "STRASSE".casefold() == "straße".casefold()
    assert "STRASSE".lower() != "straße".lower()
