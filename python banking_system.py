"""
🏦 Banking System
------------------
Features: Create Account, Deposit, Withdraw, Balance Check, Transaction History
Built with: Python OOP + SQLite

Run: python banking_system.py
"""

import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank.db")


# ---------------------------------------------------------------------------
# Database Layer
# ---------------------------------------------------------------------------
class Database:
    """Handles all SQLite connections and table setup."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._create_tables()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _create_tables(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    account_no   INTEGER PRIMARY KEY AUTOINCREMENT,
                    name         TEXT NOT NULL,
                    pin          TEXT NOT NULL,
                    balance      REAL NOT NULL DEFAULT 0,
                    created_at   TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_no   INTEGER NOT NULL,
                    type         TEXT NOT NULL,
                    amount       REAL NOT NULL,
                    balance_after REAL NOT NULL,
                    timestamp    TEXT NOT NULL,
                    FOREIGN KEY (account_no) REFERENCES accounts(account_no)
                )
            """)
            conn.commit()


# ---------------------------------------------------------------------------
# Domain Layer (OOP)
# ---------------------------------------------------------------------------
class InsufficientFundsError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class InvalidPinError(Exception):
    pass


class Account:
    """Represents a single bank account (in-memory model)."""

    def __init__(self, account_no, name, pin, balance, created_at):
        self.account_no = account_no
        self.name = name
        self.pin = pin
        self.balance = balance
        self.created_at = created_at

    def __str__(self):
        return (f"Account No: {self.account_no} | Name: {self.name} | "
                f"Balance: {self.balance:.2f} Tk | Created: {self.created_at}")


class Bank:
    """Core banking logic. Talks to the Database layer."""

    def __init__(self, db: Database):
        self.db = db

    # ---------------- Create Account ----------------
    def create_account(self, name: str, pin: str, initial_deposit: float = 0.0) -> Account:
        if not name.strip():
            raise ValueError("Name cannot be empty.")
        if not (pin.isdigit() and len(pin) == 4):
            raise ValueError("PIN must be a 4-digit number.")
        if initial_deposit < 0:
            raise ValueError("Initial deposit cannot be negative.")

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.db._connect() as conn:
            cur = conn.execute(
                "INSERT INTO accounts (name, pin, balance, created_at) VALUES (?, ?, ?, ?)",
                (name.strip(), pin, initial_deposit, created_at)
            )
            account_no = cur.lastrowid
            if initial_deposit > 0:
                self._log_transaction(conn, account_no, "DEPOSIT", initial_deposit, initial_deposit)
            conn.commit()

        return Account(account_no, name.strip(), pin, initial_deposit, created_at)

    # ---------------- Helper ----------------
    def _get_account_row(self, conn, account_no: int):
        row = conn.execute(
            "SELECT account_no, name, pin, balance, created_at FROM accounts WHERE account_no = ?",
            (account_no,)
        ).fetchone()
        if row is None:
            raise AccountNotFoundError(f"Account {account_no} does not exist.")
        return row

    def _verify_pin(self, row, pin: str):
        if row[2] != pin:
            raise InvalidPinError("Incorrect PIN.")

    def _log_transaction(self, conn, account_no, ttype, amount, balance_after):
        conn.execute(
            "INSERT INTO transactions (account_no, type, amount, balance_after, timestamp) "
            "VALUES (?, ?, ?, ?, ?)",
            (account_no, ttype, amount, balance_after,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

    # ---------------- Deposit ----------------
    def deposit(self, account_no: int, pin: str, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        with self.db._connect() as conn:
            row = self._get_account_row(conn, account_no)
            self._verify_pin(row, pin)
            new_balance = row[3] + amount
            conn.execute("UPDATE accounts SET balance = ? WHERE account_no = ?",
                         (new_balance, account_no))
            self._log_transaction(conn, account_no, "DEPOSIT", amount, new_balance)
            conn.commit()
        return new_balance

    # ---------------- Withdraw ----------------
    def withdraw(self, account_no: int, pin: str, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        with self.db._connect() as conn:
            row = self._get_account_row(conn, account_no)
            self._verify_pin(row, pin)
            if row[3] < amount:
                raise InsufficientFundsError(
                    f"Insufficient balance. Available: {row[3]:.2f} Tk")
            new_balance = row[3] - amount
            conn.execute("UPDATE accounts SET balance = ? WHERE account_no = ?",
                         (new_balance, account_no))
            self._log_transaction(conn, account_no, "WITHDRAW", amount, new_balance)
            conn.commit()
        return new_balance

    # ---------------- Balance Check ----------------
    def check_balance(self, account_no: int, pin: str) -> Account:
        with self.db._connect() as conn:
            row = self._get_account_row(conn, account_no)
            self._verify_pin(row, pin)
        return Account(*row)

    # ---------------- Transaction History ----------------
    def transaction_history(self, account_no: int, pin: str):
        with self.db._connect() as conn:
            row = self._get_account_row(conn, account_no)
            self._verify_pin(row, pin)
            rows = conn.execute(
                "SELECT type, amount, balance_after, timestamp FROM transactions "
                "WHERE account_no = ? ORDER BY id DESC", (account_no,)
            ).fetchall()
        return rows


# ---------------------------------------------------------------------------
# CLI (Presentation Layer)
# ---------------------------------------------------------------------------
class BankingCLI:
    def __init__(self):
        self.bank = Bank(Database())

    def run(self):
        menu = """
==================================
🏦  WELCOME TO PYBANK
==================================
1. Create Account
2. Deposit
3. Withdraw
4. Balance Check
5. Transaction History
6. Exit
==================================
"""
        while True:
            print(menu)
            choice = input("Choose an option (1-6): ").strip()

            try:
                if choice == "1":
                    self._create_account()
                elif choice == "2":
                    self._deposit()
                elif choice == "3":
                    self._withdraw()
                elif choice == "4":
                    self._balance_check()
                elif choice == "5":
                    self._transaction_history()
                elif choice == "6":
                    print("Thank you for banking with PyBank. Goodbye! 👋")
                    break
                else:
                    print("❌ Invalid option. Try again.")
            except (ValueError, AccountNotFoundError, InvalidPinError,
                    InsufficientFundsError) as e:
                print(f"❌ Error: {e}")

    def _create_account(self):
        print("\n--- Create Account ---")
        name = input("Enter name: ")
        pin = input("Set a 4-digit PIN: ")
        deposit = input("Initial deposit (0 if none): ").strip() or "0"
        account = self.bank.create_account(name, pin, float(deposit))
        print(f"\n✅ Account created successfully!")
        print(f"   Account No: {account.account_no}")
        print(f"   Name: {account.name}")
        print(f"   Balance: {account.balance:.2f} Tk")

    def _deposit(self):
        print("\n--- Deposit ---")
        acc_no = int(input("Account No: "))
        pin = input("PIN: ")
        amount = float(input("Amount to deposit: "))
        new_balance = self.bank.deposit(acc_no, pin, amount)
        print(f"✅ Deposit successful! New balance: {new_balance:.2f} Tk")

    def _withdraw(self):
        print("\n--- Withdraw ---")
        acc_no = int(input("Account No: "))
        pin = input("PIN: ")
        amount = float(input("Amount to withdraw: "))
        new_balance = self.bank.withdraw(acc_no, pin, amount)
        print(f"✅ Withdrawal successful! New balance: {new_balance:.2f} Tk")

    def _balance_check(self):
        print("\n--- Balance Check ---")
        acc_no = int(input("Account No: "))
        pin = input("PIN: ")
        account = self.bank.check_balance(acc_no, pin)
        print(f"💰 Current Balance: {account.balance:.2f} Tk")

    def _transaction_history(self):
        print("\n--- Transaction History ---")
        acc_no = int(input("Account No: "))
        pin = input("PIN: ")
        history = self.bank.transaction_history(acc_no, pin)
        if not history:
            print("No transactions yet.")
            return
        print(f"\n{'Type':<10}{'Amount':<12}{'Balance After':<16}{'Timestamp'}")
        print("-" * 55)
        for ttype, amount, balance_after, ts in history:
            print(f"{ttype:<10}{amount:<12.2f}{balance_after:<16.2f}{ts}")


if __name__ == "__main__":
    BankingCLI().run()