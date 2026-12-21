import pytest
from main import AccountLocked, BankError, InsufficientFunds, try_withdraw, withdraw


def test_withdraw_ok():
    assert withdraw(100, 30) == 70


def test_insufficient_funds_carries_details():
    with pytest.raises(InsufficientFunds) as info:
        withdraw(100, 150)
    assert (info.value.balance, info.value.requested) == (100, 150)
    assert str(info.value) == "cannot withdraw 150.00; balance is 100.00"


def test_hierarchy():
    assert issubclass(InsufficientFunds, BankError)
    assert issubclass(AccountLocked, BankError)
    with pytest.raises(BankError):
        withdraw(100, 1, locked=True)


def test_bad_amount_is_a_value_error_not_bank_error():
    with pytest.raises(ValueError):
        withdraw(100, 0)


def test_try_withdraw_messages():
    assert try_withdraw(5000, 1200) == "OK, new balance 3,800.00"
    assert try_withdraw(5000, 7500) == "Declined: short by 2,500.00"
    assert try_withdraw(1, 1, locked=True).startswith("Declined: account is locked")
