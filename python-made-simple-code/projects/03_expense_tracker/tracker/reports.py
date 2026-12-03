"""Calculations on a list of expenses. Nothing here reads input or prints."""

from .models import Expense


def total(expenses: list[Expense]) -> float:
    return round(sum([expense.amount for expense in expenses]), 2)


def for_month(expenses: list[Expense], month: str) -> list[Expense]:
    """Return the expenses of one month, given as '2026-12'."""
    return [expense for expense in expenses if expense.month == month]


def by_category(expenses: list[Expense]) -> dict[str, float]:
    """Return the total for each category, largest first."""
    totals: dict[str, float] = {}
    for expense in expenses:
        totals[expense.category] = totals.get(expense.category, 0) + expense.amount
    ordered = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    return {category: round(amount, 2) for category, amount in ordered}


def by_month(expenses: list[Expense]) -> dict[str, float]:
    """Return the total for each month, oldest first."""
    totals: dict[str, float] = {}
    for expense in expenses:
        totals[expense.month] = totals.get(expense.month, 0) + expense.amount
    return {month: round(totals[month], 2) for month in sorted(totals)}


def largest(expenses: list[Expense]) -> Expense | None:
    if not expenses:
        return None
    return max(expenses, key=lambda expense: expense.amount)


def over_budget(expenses: list[Expense], budgets: dict[str, float]) -> dict[str, float]:
    """Return {category: amount over the limit} for categories that went over."""
    spent = by_category(expenses)
    return {
        category: round(spent[category] - limit, 2)
        for category, limit in budgets.items()
        if spent.get(category, 0) > limit
    }
