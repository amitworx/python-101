import sys

import pytest
from main import GREETINGS, byte_report, round_trip


def test_byte_sizes():
    assert byte_report("Aé₹😀") == [
        "'A': 1 byte(s)",
        "'é': 2 byte(s)",
        "'₹': 3 byte(s)",
        "'😀': 4 byte(s)",
    ]


def test_round_trip(tmp_path):
    assert round_trip(tmp_path, GREETINGS) == GREETINGS


def test_wrong_encoding_garbles_text(tmp_path):
    path = tmp_path / "x.txt"
    path.write_text("café", encoding="utf-8")
    assert path.read_text(encoding="latin-1") == "cafÃ©"


@pytest.mark.skipif(
    sys.version_info < (3, 15), reason="UTF-8 mode is the default from 3.15"
)
def test_utf8_mode_is_default_in_315():
    assert sys.flags.utf8_mode == 1
