import pytest
from main import (
    GPS,
    Car,
    EmailNotifier,
    Engine,
    LoudEmailNotifier,
    Notifier,
    SmsNotifier,
    alert_everyone,
)


def test_polymorphism():
    out = alert_everyone([EmailNotifier("a@x"), SmsNotifier("123")], "hi")
    assert out == ["email to a@x: hi", "sms to 123: hi"]


def test_sms_is_truncated():
    msg = SmsNotifier("1").send("x" * 200)
    assert msg.endswith("…") and len(msg.split(": ", 1)[1]) == 160


def test_super_reuses_parent():
    assert LoudEmailNotifier("a@x").send("hi") == "email to a@x: HI"


def test_abstract_class_cannot_be_created():
    with pytest.raises(TypeError):
        Notifier("x")


def test_inherited_method():
    assert EmailNotifier("a").send_all(["1", "2"]) == ["email to a: 1", "email to a: 2"]


def test_composition():
    engine = Engine(100)
    car = Car("Test", engine)
    assert car.drive_to("Delhi") == ["100 hp engine started", "Test driving to Delhi"]
    assert engine.running
    assert len(Car("T", Engine(1), GPS()).drive_to("X")) == 3
