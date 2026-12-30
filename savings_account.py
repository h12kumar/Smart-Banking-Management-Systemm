from account import Account, AccountType
from transaction import TransactionType
from utils import fmt


class SavingsAccount(Account):
    DEFAULT_INTEREST_RATE = 0.025  # 2.5% annual interest

    def __init__(self, account_number, holder_name, balance,
                 interest_rate=DEFAULT_INTEREST_RATE, date_created=None):
        super().__init__(account_number, holder_name, balance,
                         AccountType.SAVINGS, date_created)
        self.interest_rate = interest_rate

    def calculate_interest(self):
        return self.balance * self.interest_rate

    def deposit(self, amount):
        if amount <= 0:
            return False
        self.balance += amount
        self._record(TransactionType.DEPOSIT, amount, "Savings Deposit")
        return True

    def __str__(self):
        return f"{super().__str__()}\nInterest Rate: {fmt(self.interest_rate * 100)}%"

    def to_file_string(self):
        return f"{super().to_file_string()}|{fmt(self.interest_rate)}"
