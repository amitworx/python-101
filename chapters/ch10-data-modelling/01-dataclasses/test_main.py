import dataclasses

import pytest
from main import Point, Product, Task


def test_generated_methods():
    a = Product("A", 10)
    assert repr(a) == "Product(name='A', price=10, tags=[], in_stock=True)"
    assert a == Product("A", 10)


def test_default_factory_gives_each_instance_its_own_list():
    a, b = Product("A", 1), Product("B", 2)
    a.tags.append("x")
    assert b.tags == []


def test_frozen():
    p = Point(1, 2)
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.x = 5
    assert hash(p) == hash(Point(1, 2))
    assert Point(0, 0).distance_to(Point(3, 4)) == 5


def test_order_and_post_init():
    assert sorted([Task(2, "b"), Task(1, "a")])[0].title == "a"
    assert Task(1, "  hi  ").title == "hi"
    with pytest.raises(ValueError):
        Task(9, "x")


def test_replace_and_asdict():
    p = Product("A", 10)
    assert dataclasses.replace(p, price=5).price == 5
    assert dataclasses.asdict(p)["name"] == "A"
