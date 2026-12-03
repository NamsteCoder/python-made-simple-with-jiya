"""Reading and writing the expenses file."""

import csv
import json
import logging

from .models import Expense, ExpenseError, InvalidExpenseError

logger = logging.getLogger(__name__)


class StorageError(ExpenseError):
    """Raised when the data file cannot be read or written."""


def load_expenses(path: str) -> list[Expense]:
    """Return the saved expenses. A missing file means an empty list."""
    try:
        with open(path, encoding="utf-8") as file:
            rows = json.load(file)
    except FileNotFoundError:
        logger.info("No file at %s yet. Starting empty.", path)
        return []
    except json.JSONDecodeError as error:
        logger.error("Cannot read %s: %s", path, error)
        raise StorageError(f"{path} is damaged and cannot be read") from None

    expenses = []
    for number, row in enumerate(rows, start=1):
        try:
            expenses.append(Expense(**row))
        except (TypeError, InvalidExpenseError) as error:
            logger.warning("Skipped record %s in %s: %s", number, path, error)
    logger.info("Loaded %s expenses from %s", len(expenses), path)
    return expenses


def save_expenses(path: str, expenses: list[Expense]) -> None:
    """Write every expense to the file."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump([expense.to_dict() for expense in expenses], file, indent=2)
    except OSError as error:
        logger.error("Cannot write %s: %s", path, error)
        raise StorageError(f"Could not save to {path}; check that the folder exists") from None
    logger.info("Saved %s expenses to %s", len(expenses), path)


def export_csv(path: str, expenses: list[Expense]) -> None:
    """Write the expenses to a CSV file that a spreadsheet can open."""
    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["day", "amount", "category", "note"])
            writer.writeheader()
            for expense in expenses:
                writer.writerow(expense.to_dict())
    except OSError as error:
        logger.error("Cannot write %s: %s", path, error)
        raise StorageError(f"Could not export to {path}") from None
    logger.info("Exported %s expenses to %s", len(expenses), path)
