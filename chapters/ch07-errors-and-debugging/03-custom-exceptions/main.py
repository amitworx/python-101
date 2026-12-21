"""Chapter 7.3: raising errors and defining your own exceptions.

Run it:
    uv run chapters/ch07-errors-and-debugging/03-custom-exceptions/main.py
"""


class BankError(Exception):
    """Base class for every error this module raises."""


class InsufficientFunds(BankError):
    def __init__(self, balance: float, requested: float) -> None:
        self.balance = balance
        self.requested = requested
        super().__init__(f"cannot withdraw {requested:,.2f}; balance is {balance:,.2f}")


class AccountLocked(BankError):
    pass


def withdraw(balance: float, amount: float, *, locked: bool = False) -> float:
    if amount <= 0:
        raise ValueError("amount must be positive")
    if locked:
        raise AccountLocked("account is locked after 3 wrong PIN attempts")
    if amount > balance:
        raise InsufficientFunds(balance, amount)
    return balance - amount


def try_withdraw(balance: float, amount: float, *, locked: bool = False) -> str:
    try:
        new_balance = withdraw(balance, amount, locked=locked)
    except InsufficientFunds as error:
        return f"Declined: short by {error.requested - error.balance:,.2f}"
    except BankError as error:  # any other bank problem
        return f"Declined: {error}"
    return f"OK, new balance {new_balance:,.2f}"


def main() -> None:
    print(try_withdraw(5000, 1200))
    print(try_withdraw(5000, 7500))
    print(try_withdraw(5000, 100, locked=True))
    try:
        withdraw(5000, -5)
    except ValueError as error:
        print("ValueError:", error)


if __name__ == "__main__":
    main()
