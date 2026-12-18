from datetime import date

from .models import Loan

VALID_PRIORITIES = ("Lav", "Normal", "Høj")


def validate_loan(
    item_name: str,
    borrower_name: str,
    loan_date: date,
    expected_return_date: date,
    estimated_value: float,
    priority: str,
    notes: str,
) -> list[str]:
    errors: list[str] = []
    if not item_name.strip():
        errors.append("Angiv navnet på genstanden.")
    elif len(item_name.strip()) > 100:
        errors.append("Genstandens navn må højst være 100 tegn.")
    if not borrower_name.strip():
        errors.append("Angiv låntagers navn.")
    elif len(borrower_name.strip()) > 100:
        errors.append("Låntagers navn må højst være 100 tegn.")
    if expected_return_date < loan_date:
        errors.append("Forventet afleveringsdato må ikke være før udlånsdatoen.")
    if estimated_value < 0:
        errors.append("Estimeret værdi må ikke være negativ.")
    if priority not in VALID_PRIORITIES:
        errors.append("Vælg en gyldig prioritet.")
    if len(notes.strip()) > 1000:
        errors.append("Noterne må højst være 1000 tegn.")
    return errors


def make_loan(
    item_name: str,
    borrower_name: str,
    loan_date: date,
    expected_return_date: date,
    estimated_value: float,
    priority: str,
    notes: str,
) -> Loan:
    errors = validate_loan(
        item_name,
        borrower_name,
        loan_date,
        expected_return_date,
        estimated_value,
        priority,
        notes,
    )
    if errors:
        raise ValueError(" ".join(errors))
    return Loan(
        id=None,
        item_name=item_name.strip(),
        borrower_name=borrower_name.strip(),
        loan_date=loan_date,
        expected_return_date=expected_return_date,
        estimated_value=round(float(estimated_value), 2),
        priority=priority,
        notes=notes.strip(),
        status="aktiv",
    )
