from datetime import date

from .models import Loan


def overdue_days(loan: Loan, today: date | None = None) -> int:
    reference_date = today or date.today()
    if loan.status != "aktiv":
        return 0
    return max(0, (reference_date - loan.expected_return_date).days)


def is_overdue(loan: Loan, today: date | None = None) -> bool:
    return overdue_days(loan, today) > 0


def priority_score(loan: Loan, today: date | None = None) -> int:
    priority_points = {"Lav": 10, "Normal": 20, "Høj": 40}
    days = overdue_days(loan, today)
    score = priority_points.get(loan.priority, 0)
    if days > 0:
        score += 50 + min(days * 2, 100)
    score += min(int(loan.estimated_value // 500), 30)
    return score


def loan_priority_explanation(loan: Loan, today: date | None = None) -> str:
    priority_points = {"Lav": 10, "Normal": 20, "Høj": 40}
    days = overdue_days(loan, today)
    value_points = min(int(loan.estimated_value // 500), 30)
    parts = [
        f"Manuel prioritet {loan.priority}: {priority_points.get(loan.priority, 0)} point",
        f"værdi: {value_points} point",
    ]
    if days > 0:
        parts.append(f"forsinkelse: {50 + min(days * 2, 100)} point")
    else:
        parts.append("forsinkelse: 0 point")
    return ", ".join(parts)
