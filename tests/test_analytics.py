from datetime import date

from borrowback.analytics import loan_statistics
from borrowback.models import Loan


def make_loan(
    borrower: str,
    status: str = "aktiv",
    returned: date | None = None,
) -> Loan:
    return Loan(
        id=None,
        item_name="Genstand",
        borrower_name=borrower,
        loan_date=date(2026, 12, 1),
        expected_return_date=date(2026, 12, 5),
        estimated_value=500,
        priority="Normal",
        notes="",
        status=status,
        actual_return_date=returned,
    )


def test_statistics_for_mixed_loans():
    loans = [
        make_loan("Anders"),
        make_loan("Anders"),
        make_loan("Mette", "returneret", date(2026, 12, 11)),
    ]

    statistics = loan_statistics(loans, date(2026, 12, 10))

    assert statistics["total"] == 3
    assert statistics["active"] == 2
    assert statistics["returned"] == 1
    assert statistics["overdue"] == 2
    assert statistics["average_duration"] == 10.0
    assert statistics["active_value"] == 1000
    assert statistics["top_borrowers"][0] == ("Anders", 2)
