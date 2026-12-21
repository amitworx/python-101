from hashing import checksum
from main import checksums, first_finished, map_in_order, safe_results


def test_map_keeps_order():
    assert map_in_order(["ccc", "a", "bb"]) == [("ccc", 3), ("a", 1), ("bb", 2)]


def test_as_completed_is_completion_order():
    assert first_finished(["ccc", "a", "bb"]) == ["a", "bb", "ccc"]


def test_processes_match_sequential():
    chunks = [b"x" * 10, b"y" * 10]
    assert checksums(chunks, workers=2) == [checksum(c) for c in chunks]


def test_worker_errors_are_reraised_by_result():
    assert safe_results(["ok", "1x"]) == {"1x": "error: bad word '1x'", "ok": "OK"}
