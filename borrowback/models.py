from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class Loan:
    id: int | None
    item_name: str
    borrower_name: str
    loan_date: date
    expected_return_date: date
    estimated_value: float
    priority: str
    notes: str
    status: str = "aktiv"
    actual_return_date: date | None = None
    created_at: datetime | None = None

    @property
    def is_returned(self) -> bool:
        return self.status == "returneret"
