from datetime import date

import pytest

from borrowback.database import LoanDatabase
from borrowback.models import Loan


@pytest.fixture
def database(tmp_path):
    return LoanDatabase(tmp_path / "test.db")


def sample_loan() -> Loan:
    return Loan(
        id=None,
        item_name="Boremaskine",
        borrower_name="Anders",
        loan_date=date(2026, 12, 18),
        expected_return_date=date(2026, 12, 23),
        estimated_value=800,
        priority="Høj",
        notes="Test",
    )


def test_create_and_get_loan(database):
    loan_id = database.create_loan(sample_loan())
    loan = database.get_loan(loan_id)

    assert loan is not None
    assert loan.item_name == "Boremaskine"
    assert loan.status == "aktiv"


def test_get_loans_by_status(database):
    database.create_loan(sample_loan())

    assert len(database.get_loans("aktiv")) == 1
    assert database.get_loans("returneret") == []


def test_update_loan(database):
    loan_id = database.create_loan(sample_loan())
    loan = database.get_loan(loan_id)
    assert loan is not None
    loan.borrower_name = "Mette"
    loan.priority = "Lav"
    database.update_loan(loan)

    updated = database.get_loan(loan_id)
    assert updated is not None
    assert updated.borrower_name == "Mette"
    assert updated.priority == "Lav"


def test_return_loan(database):
    loan_id = database.create_loan(sample_loan())

    database.return_loan(loan_id, date(2026, 12, 20))

    loan = database.get_loan(loan_id)
    assert loan is not None
    assert loan.status == "returneret"
    assert loan.actual_return_date == date(2026, 12, 20)
    assert loan not in database.get_loans("aktiv")


def test_delete_loan(database):
    loan_id = database.create_loan(sample_loan())

    database.delete_loan(loan_id)

    assert database.get_loan(loan_id) is None
