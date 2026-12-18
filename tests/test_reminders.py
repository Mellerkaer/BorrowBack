from datetime import date

from borrowback.models import Loan
from borrowback.reminders import (
    is_overdue,
    loan_priority_explanation,
    overdue_days,
    priority_score,
)


def make_loan(status: str = "aktiv", priority: str = "Normal") -> Loan:
    return Loan(
        id=1,
        item_name="Bog",
        borrower_name="Anders",
        loan_date=date(2026, 12, 1),
        expected_return_date=date(2026, 12, 10),
        estimated_value=1000,
        priority=priority,
        notes="",
        status=status,
    )


def test_overdue_loan():
    loan = make_loan()
    assert is_overdue(loan, date(2026, 12, 15))
    assert overdue_days(loan, date(2026, 12, 15)) == 5


def test_not_overdue_before_due_date():
    loan = make_loan()
    assert not is_overdue(loan, date(2026, 12, 10))
    assert overdue_days(loan, date(2026, 12, 10)) == 0


def test_returned_loan_is_not_overdue():
    loan = make_loan(status="returneret")
    assert not is_overdue(loan, date(2026, 12, 30))
    assert overdue_days(loan, date(2026, 12, 30)) == 0


def test_priority_score_counts_priority_overdue_and_value():
    normal = priority_score(make_loan(priority="Normal"), date(2026, 12, 15))
    high = priority_score(make_loan(priority="Høj"), date(2026, 12, 15))
    assert high > normal


def test_priority_explanation_is_understandable():
    explanation = loan_priority_explanation(make_loan(priority="Høj"), date(2026, 12, 15))
    assert "Høj" in explanation
    assert "forsinkelse" in explanation
    assert "værdi" in explanation
