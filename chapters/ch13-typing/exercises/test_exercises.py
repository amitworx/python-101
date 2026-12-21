from pathlib import Path

import pytest
from ex1_lru_cache import LRUCache
from ex2_shapes_protocol import Circle, Plot, largest
from ex3_http_methods import is_idempotent, is_safe
from ex4_paginate import paginate
from ex5_typed_before import quantity_of, total_quantity
from mypy import api

HERE = Path(__file__).parent


def test_lru():
    c: LRUCache[str, int] = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1
    c.put("c", 3)
    assert c.get("b") is None and c.get("a") == 1 and len(c) == 2
    with pytest.raises(ValueError):
        LRUCache(0)


def test_largest():
    assert largest([Circle(1), Plot(2, 2)]) == Plot(2, 2)


def test_http():
    assert is_safe("GET") and not is_safe("DELETE")
    assert is_idempotent("PUT") and not is_idempotent("POST")


def test_paginate():
    pages = list(paginate(list(range(5)), 2))
    assert [list(p.items) for p in pages] == [[0, 1], [2, 3], [4]]
    assert [p.has_next for p in pages] == [True, True, False]
    assert len(list(paginate([], 3))) == 1


def test_typed_before():
    rows = [{"sku": "a", "quantity": 2}, {"sku": "b", "quantity": 3}]
    assert quantity_of(rows, "z") is None and total_quantity(rows) == 5


def test_all_exercises_pass_strict_mypy():
    files = [str(p) for p in sorted(HERE.glob("ex*.py"))]
    out, _, status = api.run([*files, "--strict", "--no-incremental"])
    assert status == 0, out
