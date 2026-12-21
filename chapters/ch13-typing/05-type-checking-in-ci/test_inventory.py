import json
from pathlib import Path

from inventory import Inventory, Item
from mypy import api

HERE = Path(__file__).parent


def test_inventory(tmp_path):
    path = tmp_path / "stock.json"
    path.write_text(
        json.dumps([{"sku": "A", "name": "Pens", "quantity": 2, "reorder_at": 5}])
    )
    inv = Inventory.load(path)
    assert inv.quantity_of("A") == 2 and inv.quantity_of("nope") == 0
    assert [i.sku for i in inv.low_stock()] == ["A"]
    assert not Item("B", "x", 9, 1).needs_reorder


def test_inventory_is_strict_clean():
    out, _, status = api.run(
        [str(HERE / "inventory.py"), "--strict", "--no-incremental"]
    )
    assert status == 0, out


def test_plain_mypy_is_quiet_but_strict_is_not():
    out, _, status = api.run([str(HERE / "before.py"), "--no-incremental"])
    assert status == 0, out
    out, _, status = api.run([str(HERE / "before.py"), "--strict", "--no-incremental"])
    assert status == 1 and "Found 4 errors" in out
