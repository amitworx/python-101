"""Exercise 9.2: a SavingsAccount that inherits from BankAccount and adds interest."""

import importlib.util
from pathlib import Path

_path = Path(__file__).parents[1] / "01-classes-and-instances" / "main.py"
_spec = importlib.util.spec_from_file_location("bank_account", _path)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
BankAccount = _module.BankAccount


class SavingsAccount(BankAccount):
    def __init__(
        self, owner: str, balance: float = 0.0, rate_percent: float = 4.0
    ) -> None:
        super().__init__(owner, balance)
        self.rate_percent = rate_percent

    def add_monthly_interest(self) -> float:
        interest = round(self.balance * self.rate_percent / 100 / 12, 2)
        if interest > 0:
            self.deposit(interest)
        return interest
