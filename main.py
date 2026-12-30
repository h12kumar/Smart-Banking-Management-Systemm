import math
import os

from account import AccountType
from bank import Bank


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause_screen():
    input("\nPress Enter to continue...")


def read_word(prompt):
    words = input(prompt).split()
    return words[0] if words else ""


def read_amount(prompt):
    while True:
        try:
            value = float(input(prompt))
            if math.isfinite(value):
                return value
        except ValueError:
            pass
        print("Please enter a valid number.")


def create_account(bank):
    print("\n=== Create New Account ===")
    name = input("Enter holder name: ")
    amount = read_amount("Enter initial balance: $")
    choice = read_word("Enter account type (1 for Savings, 2 for Checking): ")
    type_ = AccountType.SAVINGS if choice == "1" else AccountType.CHECKING
    if bank.create_account(name, amount, type_):
        print("Account created successfully!")


def main_menu(bank, choice):
    """Return False when the user chooses Exit."""
    if choice == "1":
        print("\n=== Admin Login ===")
        username = read_word("Username: ")
        bank.admin_login(username, read_word("Password: "))
    elif choice == "2":
        create_account(bank)
    elif choice in ("3", "4"):
        action, word = ((bank.deposit, "Deposit") if choice == "3"
                        else (bank.withdraw, "Withdraw"))
        print(f"\n=== {word} ===")
        number = read_word("Enter account number: ")
        action(number, read_amount(f"Enter amount to {word.lower()}: $"))
    elif choice == "5":
        print("\n=== Transfer Funds ===")
        source = read_word("Enter source account number: ")
        target = read_word("Enter destination account number: ")
        bank.transfer(source, target, read_amount("Enter amount to transfer: $"))
    elif choice == "6":
        print("\n=== View Account Details ===")
        bank.display_account(read_word("Enter account number: "))
    elif choice == "7":
        print("\n=== View Transaction History ===")
        bank.display_transaction_history(read_word("Enter account number: "))
    elif choice == "8":
        bank.display_statistics()
    elif choice == "9":
        print("Thank you for using Smart Banking Management System!")
        return False
    else:
        print("Invalid choice! Please try again.")
    return True


def admin_menu(bank, choice):
    if choice == "1":
        create_account(bank)
    elif choice == "2":
        print("\n=== Close Account ===")
        bank.close_account(read_word("Enter account number to close: "))
    elif choice == "3":
        bank.display_all_accounts()
    elif choice == "4":
        bank.display_all_transactions()
    elif choice == "5":
        bank.apply_interest_to_all_accounts()
    elif choice == "6":
        bank.display_statistics()
    elif choice == "7":
        print("\n=== Create New Admin ===")
        username = read_word("Enter username: ")
        password = read_word("Enter password: ")
        is_super = read_word("Is super admin? (1 for Yes, 0 for No): ") == "1"
        bank.create_admin(username, password, is_super)
    elif choice == "8":
        print("\n=== Remove Admin ===")
        bank.remove_admin(read_word("Enter username to remove: "))
    elif choice == "9":
        bank.list_admins()
    elif choice == "10":
        bank.admin_logout()
    else:
        print("Invalid choice! Please try again.")


def main():
    bank = Bank("Smart Banking Management System", "data/")
    try:
        running = True
        while running:
            clear_screen()
            if bank.is_admin_logged_in():
                bank.display_admin_menu()
                admin_menu(bank, read_word("Enter your choice: "))
                pause_screen()
            else:
                bank.display_main_menu()
                running = main_menu(bank, read_word("Enter your choice: "))
                if running:
                    pause_screen()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
    finally:
        bank.save_all_data()


if __name__ == "__main__":
    main()
