import os

from account import Account, AccountType
from admin import Admin
from checking_account import CheckingAccount
from date import Date
from savings_account import SavingsAccount
from transaction import Transaction, TransactionType
from utils import fmt


class Bank:
    def __init__(self, name, data_directory="data/"):
        self.name = name
        self.accounts = []
        self.admins = []
        self.current_admin = None
        self.accounts_file = os.path.join(data_directory, "accounts.dat")
        self.transactions_file = os.path.join(data_directory, "transactions.dat")
        self.admins_file = os.path.join(data_directory, "admins.dat")
        os.makedirs(data_directory, exist_ok=True)
        self.load_all_data()

    # ----- Admin operations -----
    def admin_login(self, username, password):
        for admin in self.admins:
            if admin.authenticate(username, password):
                self.current_admin = admin
                print("Admin logged in successfully!")
                return True
        print("Invalid username or password!")
        return False

    def admin_logout(self):
        self.current_admin = None
        print("Admin logged out successfully!")

    def is_admin_logged_in(self):
        return self.current_admin is not None

    def _is_super_admin(self):
        return self.current_admin is not None and self.current_admin.is_super_admin

    def create_admin(self, username, password, is_super_admin=False):
        if not self._is_super_admin():
            print("Only super admins can create new admins!")
            return False
        if any(a.username == username for a in self.admins):
            print("Username already exists!")
            return False
        self.admins.append(Admin.create(username, password, is_super_admin))
        self.save_admins()
        print("Admin created successfully!")
        return True

    def remove_admin(self, username):
        if not self._is_super_admin():
            print("Only super admins can remove admins!")
            return False
        remaining = [a for a in self.admins if a.username != username]
        if len(remaining) == len(self.admins):
            print("Admin not found!")
            return False
        self.admins = remaining
        self.save_admins()
        print("Admin removed successfully!")
        return True

    def list_admins(self):
        print("\n=== Admin List ===")
        for admin in self.admins:
            admin.display_info()
            print("-------------------")

    # ----- Account operations -----
    def find_account(self, number):
        return next((a for a in self.accounts if a.account_number == number), None)

    def create_account(self, holder_name, initial_balance, type_, rate_or_overdraft=0.0):
        if not holder_name:
            print("Holder name cannot be empty!")
            return False
        if initial_balance < 0:
            print("Initial balance cannot be negative!")
            return False
        number = Account.generate_account_number()
        if type_ == AccountType.SAVINGS:
            account = SavingsAccount(number, holder_name, initial_balance,
                                     rate_or_overdraft if rate_or_overdraft > 0 else 0.025)
        else:
            account = CheckingAccount(number, holder_name, initial_balance,
                                      rate_or_overdraft if rate_or_overdraft > 0 else 500.0)
        self.accounts.append(account)
        self.save_accounts()
        print("Account created successfully!")
        print(f"Account Number: {number}")
        return True

    def close_account(self, number):
        account = self.find_account(number)
        if not account:
            print("Account not found!")
            return False
        self.accounts.remove(account)
        self.save_accounts()
        print("Account closed successfully!")
        return True

    # ----- Transaction operations -----
    def deposit(self, number, amount):
        account = self.find_account(number)
        if not account:
            print("Account not found!")
            return False
        if amount <= 0:
            print("Amount must be positive!")
            return False
        success = account.deposit(amount)
        if success:
            self.save_accounts()
            print(f"Deposit successful! New balance: ${fmt(account.balance)}")
        else:
            print("Deposit failed!")
        return success

    def withdraw(self, number, amount):
        account = self.find_account(number)
        if not account:
            print("Account not found!")
            return False
        if amount <= 0:
            print("Amount must be positive!")
            return False
        success = account.withdraw(amount)
        if success:
            self.save_accounts()
            print(f"Withdrawal successful! New balance: ${fmt(account.balance)}")
        else:
            print("Withdrawal failed! Insufficient funds.")
        return success

    def transfer(self, from_number, to_number, amount):
        source = self.find_account(from_number)
        target = self.find_account(to_number)
        if not source:
            print("Source account not found!")
            return False
        if not target:
            print("Destination account not found!")
            return False
        if amount <= 0:
            print("Amount must be positive!")
            return False
        if source.balance < amount:
            print("Insufficient funds!")
            return False
        source.withdraw(amount)
        target.deposit(amount)
        source.add_transaction(Transaction(
            from_number, TransactionType.TRANSFER_OUT, amount, source.balance,
            f"Transfer to {to_number}", to_number))
        target.add_transaction(Transaction(
            to_number, TransactionType.TRANSFER_IN, amount, target.balance,
            f"Transfer from {from_number}", from_number))
        self.save_accounts()
        print("Transfer successful!")
        print(f"Transferred: ${fmt(amount)} from {from_number} to {to_number}")
        return True

    # ----- Interest -----
    def apply_interest_to_all_accounts(self):
        if not self.is_admin_logged_in():
            print("Admin must be logged in to apply interest!")
            return False
        count = 0
        for account in self.accounts:
            if account.type == AccountType.SAVINGS:
                account.deposit(account.calculate_interest())
                count += 1
        if count:
            self.save_accounts()
            print(f"Interest applied to {count} savings accounts!")
            return True
        print("No savings accounts found!")
        return False

    # ----- Display -----
    def display_account(self, number):
        account = self.find_account(number)
        print(f"\n{account}" if account else "Account not found!")

    def display_all_accounts(self):
        print("\n=== All Accounts ===")
        if not self.accounts:
            print("No accounts found!")
            return
        for account in self.accounts:
            print(f"\n{account}")
            print("-------------------")

    def display_transaction_history(self, number):
        account = self.find_account(number)
        if account:
            account.display_transaction_history()
        else:
            print("Account not found!")

    def display_all_transactions(self):
        print("\n=== All Transactions ===")
        with_history = [a for a in self.accounts if a.transactions]
        for account in with_history:
            print(f"\nAccount: {account.account_number}")
            account.display_transaction_history()
        if not with_history:
            print("No transactions found!")

    # ----- Statistics -----
    def display_statistics(self):
        print("\n=== Bank Statistics ===")
        print(f"Total Accounts: {len(self.accounts)}")
        print(f"Total Balance: ${sum(a.balance for a in self.accounts):.2f}")
        print(f"Total Deposits: ${self._total(TransactionType.DEPOSIT, TransactionType.TRANSFER_IN):.2f}")
        print(f"Total Withdrawals: ${self._total(TransactionType.WITHDRAWAL, TransactionType.TRANSFER_OUT):.2f}")

    def _total(self, *types):
        return sum(t.amount for a in self.accounts
                   for t in a.transactions if t.type in types)

    # ----- Files -----
    @staticmethod
    def _read_lines(path):
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as file:
            return [line for line in file.read().splitlines() if line]

    @staticmethod
    def _write_lines(path, lines):
        with open(path, "w", encoding="utf-8") as file:
            file.writelines(line + "\n" for line in lines)

    def load_all_data(self):
        self.load_admins()
        self.load_accounts()
        self.load_transactions()

    def save_all_data(self):
        self.save_accounts()
        self.save_admins()
        self.save_transactions()

    def load_accounts(self):
        classes = {"SAVINGS": SavingsAccount, "CHECKING": CheckingAccount}
        for line in self._read_lines(self.accounts_file):
            # number|name|type|balance|date|rate_or_overdraft
            number, name, type_, balance, created, extra = line.split("|")
            self.accounts.append(classes[type_](
                number, name, float(balance), float(extra),
                Date.from_string(created)))

    def save_accounts(self):
        self._write_lines(self.accounts_file,
                          [a.to_file_string() for a in self.accounts])

    def load_admins(self):
        self.admins = [Admin.from_file_string(line)
                       for line in self._read_lines(self.admins_file)]
        if not self.admins:
            self.admins.append(Admin.create("admin", "admin123", True))
            self.save_admins()
            print("Default admin created! Username: admin, Password: admin123")

    def save_admins(self):
        self._write_lines(self.admins_file,
                          [a.to_file_string() for a in self.admins])

    def load_transactions(self):
        for line in self._read_lines(self.transactions_file):
            transaction = Transaction.from_file_string(line)
            account = self.find_account(transaction.account_number)
            if account:
                account.add_transaction(transaction)

    def save_transactions(self):
        self._write_lines(self.transactions_file,
                          [t.to_file_string() for a in self.accounts
                           for t in a.transactions])

    # ----- Menus -----
    def display_main_menu(self):
        print(f"\n========== {self.name} ==========")
        print("1. Admin Login\n2. Create New Account\n3. Deposit\n4. Withdraw\n"
              "5. Transfer Funds\n6. View Account Details\n"
              "7. View Transaction History\n8. Bank Statistics\n9. Exit")
        print("================================")

    def display_admin_menu(self):
        print("\n========== Admin Menu ==========")
        print("1. Create New Account\n2. Close Account\n3. View All Accounts\n"
              "4. View All Transactions\n5. Apply Interest to All Accounts\n"
              "6. Bank Statistics\n7. Create New Admin\n8. Remove Admin\n"
              "9. List All Admins\n10. Logout")
        print("================================")
