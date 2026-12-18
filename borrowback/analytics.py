from collections import Counter
from datetime import date

from .models import Loan
from .reminders import is_overdue


def loan_statistics(loans: list[Loan], today: date | None = None) -> dict:
    active = [loan for loan in loans if loan.status == "aktiv"]
    returned = [loan for loan in loans if loan.status == "returneret"]
    overdue = [loan for loan in active if is_overdue(loan, today)]

    durations = [
        (loan.actual_return_date - loan.loan_date).days
        for loan in returned
        if loan.actual_return_date is not None
    ]

    borrower_counts = Counter(loan.borrower_name for loan in active)
    return {
        "total": len(loans),
        "active": len(active),
        "returned": len(returned),
        "overdue": len(overdue),
        "average_duration": round(sum(durations) / len(durations), 1) if durations else 0.0,
        "active_value": round(sum(loan.estimated_value for loan in active), 2),
        "top_borrowers": borrower_counts.most_common(5),
    }
