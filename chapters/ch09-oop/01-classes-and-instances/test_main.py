import pytest
from main import BankAccount


def test_new_account():
    acc = BankAccount("Asha", 100)
    assert (acc.owner, acc.balance, acc.history) == ("Asha", 100, [])


def test_deposit_and_withdraw():
    acc = BankAccount("Asha")
    acc.deposit(500)
    acc.withdraw(120.5)
    assert acc.balance == 379.5
    assert acc.history == ["+500.00", "-120.50"]


def test_rules():
    acc = BankAccount("Ravi", 10)
    with pytest.raises(ValueError):
        acc.deposit(0)
    with pytest.raises(ValueError):
        acc.withdraw(11)
    with pytest.raises(ValueError):
        acc.withdraw(-5)
    assert acc.balance == 10


def test_instances_are_independent_but_share_class_attribute():
    a, b = BankAccount("A"), BankAccount("B")
    a.deposit(1)
    assert b.history == []
    assert a.bank_name == b.bank_name == "Python Bank"
