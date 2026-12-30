from account import Account, AccountType
from transaction import TransactionType
from utils import fmt


class CheckingAccount(Account):
    DEFAULT_OVERDRAFT_LIMIT = 500.0

    def __init__(self, account_number, holder_name, balance,
                 overdraft_limit=DEFAULT_OVERDRAFT_LIMIT, date_created=None):
        super().__init__(account_number, holder_name, balance,
                         AccountType.CHECKING, date_created)
        self.overdraft_limit = overdraft_limit

    def withdraw(self, amount):
        if amount <= 0 or self.balance + self.overdraft_limit < amount:
            return False
        self.balance -= amount
        self._record(TransactionType.WITHDRAWAL, amount, "Checking Withdrawal")
        return True

    def __str__(self):
        return f"{super().__str__()}\nOverdraft Limit: ${fmt(self.overdraft_limit)}"

    def to_file_string(self):
        return f"{super().to_file_string()}|{fmt(self.overdraft_limit)}"
