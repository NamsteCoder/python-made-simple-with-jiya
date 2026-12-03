"""What an expense is, and the rules a valid expense must obey."""

from datetime import date

CATEGORIES = ["food", "travel", "rent", "bills", "shopping", "health", "other"]


class ExpenseError(Exception):
    """Base class for every error this application raises on purpose."""


class InvalidExpenseError(ExpenseError):
    """Raised when the details of an expense break a rule."""


class Expense:
    def __init__(self, day: str, amount: float, category: str, note: str = "") -> None:
        try:
            date.fromisoformat(day)
        except ValueError:
            raise InvalidExpenseError(f"'{day}' is not a date like 2026-12-03") from None
        if amount <= 0:
            raise InvalidExpenseError("The amount must be more than zero")
        category = category.strip().lower()
        if category not in CATEGORIES:
            raise InvalidExpenseError(f"Unknown category '{category}'")

        self.day = day
        self.amount = round(float(amount), 2)
        self.category = category
        self.note = note.strip()

    @property
    def month(self) -> str:
        """The year and month, such as '2026-12'."""
        return self.day[:7]

    def to_dict(self) -> dict[str, str | float]:
        return {
            "day": self.day,
            "amount": self.amount,
            "category": self.category,
            "note": self.note,
        }

    def __repr__(self) -> str:
        return f"Expense({self.day!r}, {self.amount}, {self.category!r}, {self.note!r})"
