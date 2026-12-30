import random
from enum import Enum

from date import Date
from utils import fmt


class TransactionType(Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"
    INTEREST_CREDITED = "INTEREST_CREDITED"
    FEE_CHARGED = "FEE_CHARGED"


class Transaction:
    def __init__(self, account_number, type_, amount, balance_after, description,
                 related_account_number="", transaction_id=None, date=None):
        self.transaction_id = transaction_id or f"TXN{random.randint(100000, 999999)}"
        self.account_number = account_number
        self.type = type_
        self.amount = amount
        self.balance_after = balance_after
        self.date = date or Date.current()
        self.description = description
        self.related_account_number = related_account_number

    def __str__(self):
        text = (f"[{self.transaction_id}] {self.date} - {self.type.value}: "
                f"${self.amount:.2f} | Balance: ${self.balance_after:.2f}")
        return f"{text} | {self.description}" if self.description else text

    def to_file_string(self):
        return "|".join([
            self.transaction_id, self.account_number, self.type.value,
            fmt(self.amount), fmt(self.balance_after), str(self.date),
            self.description, self.related_account_number,
        ])

    @classmethod
    def from_file_string(cls, line):
        parts = line.split("|")
        parts += [""] * (8 - len(parts))
        return cls(parts[1], TransactionType(parts[2]), float(parts[3]),
                   float(parts[4]), parts[6], parts[7],
                   transaction_id=parts[0], date=Date.from_string(parts[5]))
