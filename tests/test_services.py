from datetime import date

import pytest

from borrowback.services import make_loan, validate_loan


def test_make_loan():
    loan = make_loan(
        " Boremaskine ",
        " Anders ",
        date(2026, 12, 18),
        date(2026, 12, 23),
        800,
        "Høj",
        " Godt husgeråd ",
    )

    assert loan.item_name == "Boremaskine"
    assert loan.borrower_name == "Anders"
    assert loan.notes == "Godt husgeråd"
    assert loan.status == "aktiv"


def test_reject_missing_name():
    errors = validate_loan("", "Anders", date(2026, 12, 18), date(2026, 12, 23), 800, "Normal", "")
    assert "Angiv navnet på genstanden." in errors


def test_reject_negative_value():
    errors = validate_loan("Bog", "Anders", date(2026, 12, 18), date(2026, 12, 23), -1, "Lav", "")
    assert "Estimeret værdi må ikke være negativ." in errors


def test_reject_return_date_before_loan_date():
    errors = validate_loan("Bog", "Anders", date(2026, 12, 18), date(2026, 12, 17), 100, "Lav", "")
    assert "Forventet afleveringsdato må ikke være før udlånsdatoen." in errors


def test_make_loan_raises_for_invalid_data():
    with pytest.raises(ValueError):
        make_loan("", "", date.today(), date.today(), -1, "Ukendt", "")
