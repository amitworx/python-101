"""Chapter 9.1: classes, instances, attributes and methods.

Run it:
    uv run chapters/ch09-oop/01-classes-and-instances/main.py
"""


class BankAccount:
    """A simple bank account that keeps its own balance and history."""

    bank_name = "Python Bank"  # class attribute: shared by every account

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner  # instance attributes: each account has its own
        self.balance = balance
        self.history: list[str] = []

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount
        self.history.append(f"+{amount:,.2f}")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        self.history.append(f"-{amount:,.2f}")

    def summary(self) -> str:
        return f"{self.owner} @ {self.bank_name}: {self.balance:,.2f} ({len(self.history)} transaction(s))"


def main() -> None:
    asha = BankAccount("Asha", 1000)
    ravi = BankAccount("Ravi")
    asha.deposit(500)
    asha.withdraw(200)
    ravi.deposit(50)
    print(asha.summary())
    print(ravi.summary())
    print(asha.history)
    print(type(asha).__name__, isinstance(asha, BankAccount))
    print(BankAccount.deposit)  # the function, defined once on the class
    BankAccount.deposit(ravi, 25)  # what ravi.deposit(25) really does
    print(ravi.balance)


if __name__ == "__main__":
    main()
