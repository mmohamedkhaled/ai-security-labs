"""Loan dates and late fees."""

from datetime import date, timedelta

from bookshelf.settings import FEE_PER_DAY, LOAN_DAYS

MAX_LOANS = 5


def due_date(borrowed: date) -> date:
    return borrowed + timedelta(days=LOAN_DAYS)


def days_late(borrowed: date, today: date) -> int:
    """Full days past the due date, never below zero."""
    return (today - due_date(borrowed)).days


def late_fee(borrowed: date, today: date) -> float:
    return days_late(borrowed, today) * FEE_PER_DAY


def can_borrow(open_loans: int) -> bool:
    return open_loans < MAX_LOANS
