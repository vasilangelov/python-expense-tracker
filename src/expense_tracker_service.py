from contextlib import closing
import math
import sqlite3
from datetime import datetime

import settings

class ExpenseTrackerService:
    def on_before_init(self):
        self._init_db()

    def get_expenses(self):
        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            return connection.execute("SELECT id, amount, date, category, note FROM expenses").fetchall()

    def get_monthly_expenses(self):
        current_month = datetime.now().strftime("%m-%Y")

        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            expenses = connection.execute("""
                SELECT category, SUM(amount) AS total_category_amount 
                FROM expenses 
                WHERE substr(date, 4) = ?
                GROUP BY category
            """, (current_month,)).fetchall()
            total_monthly_expenses = connection.execute("SELECT SUM(amount) FROM expenses WHERE substr(date, 4) = ?", (current_month,)).fetchone()[0] or 0

        expenses_dict = { category: total for category, total in expenses }

        return expenses_dict, total_monthly_expenses

    def get_all_time_expenses(self):
        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            expenses = connection.execute("""
                SELECT category, SUM(amount) AS total_category_amount 
                FROM expenses 
                GROUP BY category
            """).fetchall()
            total_all_time_expenses = connection.execute("SELECT SUM(amount) FROM expenses").fetchone()[0] or 0

        expenses_dict = { category: total for category, total in expenses }

        return expenses_dict, total_all_time_expenses

    def add_expense(self, amount: str, date: str, category: str, note: str):
        parsed_expense = self._parse_expense(amount, date, category, note)

        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            connection.execute(
                "INSERT INTO expenses (amount, date, category, note) VALUES (?, ?, ?, ?)",
                (parsed_expense["amount"], parsed_expense["date"], parsed_expense["category"], parsed_expense["note"])
            )
            connection.commit()

    def update_expense(self, expense_id: int, amount: str, date: str, category: str, note: str):
        parsed_expense = self._parse_expense(amount, date, category, note)

        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            connection.execute(
                "UPDATE expenses SET amount = ?, date = ?, category = ?, note = ? WHERE id = ?",
                (parsed_expense["amount"], parsed_expense["date"], parsed_expense["category"], parsed_expense["note"], expense_id)
            )
            connection.commit()

    def delete_expense(self, expense_id: int):
        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            connection.commit()

    def _parse_expense(self, amount: str, date: str, category: str, note: str):
        if not amount:
            raise ValueError("Amount is required.")

        try:
            amount_as_float = float(amount)
        except ValueError:
            raise ValueError("Amount must be a number.")
        
        if amount_as_float <= 0 or not math.isfinite(amount_as_float):
            raise ValueError("Amount must be a positive number.")

        if not date:
            raise ValueError("Date is required.")

        try:
            datetime.strptime(date, "%d-%m-%Y")
        except ValueError:
            raise ValueError("Date must be in DD-MM-YYYY format.")

        if not category:
            raise ValueError("Category is required.")

        return {
            "amount": amount_as_float,
            "date": date,
            "category": category,
            "note": note
        }

    def _init_db(self):
        with closing(sqlite3.connect(settings.DB_FILENAME)) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    note TEXT
                )
            """)
            connection.commit()
