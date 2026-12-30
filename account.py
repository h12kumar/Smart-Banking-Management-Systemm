import random
from enum import Enum

from date import Date
from transaction import Transaction, TransactionType
from utils import fmt


class AccountType(Enum):
    SAVINGS = "SAVINGS"
    CHECKING = "CHECKING"


class Account:
    def __init__(self, account_number, holder_name, balance, type_, date_created=None):
        self.account_number = account_number
        self.holder_name = holder_name
        self.balance = balance
        self.type = type_
        self.date_created = date_created or Date.current()
        self.transactions = []

    @staticmethod
    def generate_account_number():
        return f"ACC{random.randint(100000, 999999)}"

    def _record(self, type_, amount, description):
        self.add_transaction(Transaction(
            self.account_number, type_, amount, self.balance, description))

    def deposit(self, amount):
        if amount <= 0:
            return False
        self.balance += amount
        self._record(TransactionType.DEPOSIT, amount, "Deposit")
        return True

    def withdraw(self, amount):
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        self._record(TransactionType.WITHDRAWAL, amount, "Withdrawal")
        return True

    def calculate_interest(self):
        return 0.0

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def display_transaction_history(self):
        print(f"\n=== Transaction History for Account {self.account_number} ===")
        if not self.transactions:
            print("No transactions found.")
            return
        for transaction in self.transactions:
            print(transaction)

    def __str__(self):
        return (f"Account Number: {self.account_number}\n"
                f"Holder Name: {self.holder_name}\n"
                f"Type: {self.type.value.title()}\n"
                f"Balance: ${self.balance:.2f}\n"
                f"Date Created: {self.date_created}\n"
                f"Transactions: {len(self.transactions)}")

    def to_file_string(self):
        return "|".join([self.account_number, self.holder_name, self.type.value,
                         fmt(self.balance), str(self.date_created)])
