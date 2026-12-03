"""The text menu: all input and printing lives here."""

import logging
from datetime import date

from . import reports, storage
from .models import CATEGORIES, Expense, ExpenseError, InvalidExpenseError

logger = logging.getLogger(__name__)

DATA_FILE = "data/expenses.json"
EXPORT_FILE = "data/expenses.csv"
BUDGETS: dict[str, float] = {"food": 3000, "travel": 1500, "shopping": 2000}


def read_amount(prompt: str) -> float:
    """Ask until the user types a number."""
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Please type a number, such as 250 or 99.50.")


def add_expense(expenses: list[Expense]) -> None:
    today = date.today().isoformat()
    day = input(f"Date (YYYY-MM-DD, Enter for {today}): ").strip() or today
    amount = read_amount("Amount: ")
    category = input(f"Category ({', '.join(CATEGORIES)}): ")
    note = input("Note (optional): ")
    try:
        expense = Expense(day, amount, category, note)
    except InvalidExpenseError as error:
        print(f"Not added: {error}.")
        return
    expenses.append(expense)
    storage.save_expenses(DATA_FILE, expenses)
    print(f"Added: {expense.day}  {expense.category}  {expense.amount:.2f}")


def show_all(expenses: list[Expense]) -> None:
    if not expenses:
        print("No expenses yet.")
        return
    for number, expense in enumerate(sorted(expenses, key=lambda e: e.day), start=1):
        print(
            f"{number:>3}  {expense.day}  {expense.category:<9}"
            f"{expense.amount:>10.2f}  {expense.note}"
        )
    print(f"{'Total':>25}{reports.total(expenses):>10.2f}")


def monthly_report(expenses: list[Expense]) -> None:
    month = input("Month (YYYY-MM): ").strip()
    chosen = reports.for_month(expenses, month)
    if not chosen:
        print(f"No expenses in {month}.")
        return
    print(f"Report for {month}: {len(chosen)} expenses, total {reports.total(chosen):.2f}")
    for category, amount in reports.by_category(chosen).items():
        print(f"  {category:<9}{amount:>10.2f}")
    biggest = reports.largest(chosen)
    if biggest is not None:
        print(f"Largest: {biggest.amount:.2f} on {biggest.day} ({biggest.note or biggest.category})")
    for category, extra in reports.over_budget(chosen, BUDGETS).items():
        print(f"  Over budget on {category} by {extra:.2f}")


def yearly_overview(expenses: list[Expense]) -> None:
    if not expenses:
        print("No expenses yet.")
        return
    for month, amount in reports.by_month(expenses).items():
        print(f"  {month}{amount:>10.2f}")


def export(expenses: list[Expense]) -> None:
    storage.export_csv(EXPORT_FILE, expenses)
    print(f"Exported {len(expenses)} expenses to {EXPORT_FILE}")


ACTIONS = {
    "1": ("Add an expense", add_expense),
    "2": ("Show all expenses", show_all),
    "3": ("Monthly report", monthly_report),
    "4": ("Totals by month", yearly_overview),
    "5": ("Export to CSV", export),
}


def run() -> None:
    try:
        expenses = storage.load_expenses(DATA_FILE)
    except ExpenseError as error:
        print(f"Cannot start: {error}.")
        return
    print(f"Loaded {len(expenses)} expenses.")

    while True:
        print("\n--- EXPENSE TRACKER ---")
        for key, (label, _) in ACTIONS.items():
            print(f"{key}. {label}")
        print("0. Quit")
        choice = input("Choose: ").strip()
        if choice == "0":
            print("Goodbye!")
            return
        if choice not in ACTIONS:
            print("Please choose a number from the menu.")
            continue
        try:
            ACTIONS[choice][1](expenses)
        except ExpenseError as error:
            logger.error("Action %s failed: %s", choice, error)
            print(f"Sorry, that did not work: {error}.")
