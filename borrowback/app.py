from datetime import date, timedelta
from pathlib import Path

import streamlit as st

from borrowback.database import DatabaseError, LoanDatabase
from borrowback.reminders import is_overdue, overdue_days, priority_score
from borrowback.services import VALID_PRIORITIES, make_loan

DATABASE_PATH = Path(__file__).resolve().parent.parent / "data" / "borrowback.db"


@st.cache_resource
def get_database() -> LoanDatabase:
    return LoanDatabase(DATABASE_PATH)


def format_price(value: float) -> str:
    return f"{value:,.0f} kr."


def show_dashboard(database: LoanDatabase) -> None:
    st.header("Oversigt")
    loans = database.get_loans()
    active = [loan for loan in loans if loan.status == "aktiv"]
    returned = [loan for loan in loans if loan.status == "returneret"]
    overdue = [loan for loan in active if is_overdue(loan)]

    columns = st.columns(3)
    columns[0].metric("Aktive udlån", len(active))
    columns[1].metric("Forsinkede udlån", len(overdue))
    columns[2].metric("Returneret", len(returned))

    st.subheader("Forsinkede udlån")
    overdue.sort(key=lambda loan: (-priority_score(loan), loan.expected_return_date))
    if overdue:
        for loan in overdue:
            st.warning(
                f"{loan.item_name} ligger hos {loan.borrower_name} "
                f"– {overdue_days(loan)} dag(e) forsinket"
            )
    else:
        st.success("Ingen forsinkede udlån.")


def show_create(database: LoanDatabase) -> None:
    st.header("Opret udlån")
    with st.form("create_loan"):
        item_name = st.text_input("Genstand")
        borrower_name = st.text_input("Låntager")
        loan_date = st.date_input("Udlånsdato", value=date.today(), format="DD-MM-YYYY")
        expected_date = st.date_input(
            "Forventet returnering",
            value=date.today() + timedelta(days=7),
            format="DD-MM-YYYY",
        )
        value = st.number_input("Estimeret værdi i kr.", min_value=0.0, step=50.0)
        priority = st.selectbox("Prioritet", VALID_PRIORITIES)
        notes = st.text_area("Noter")
        submitted = st.form_submit_button("Gem")

    if submitted:
        try:
            loan = make_loan(
                item_name,
                borrower_name,
                loan_date,
                expected_date,
                value,
                priority,
                notes,
            )
            database.create_loan(loan)
            st.success("Udlånet blev gemt.")
        except ValueError as error:
            st.error(str(error))
        except DatabaseError as error:
            st.error(str(error))


def show_loans(database: LoanDatabase) -> None:
    st.header("Alle udlån")
    loans = database.get_loans()
    if not loans:
        st.info("Der er endnu ingen udlån.")
        return

    search = st.text_input("Søg efter genstand eller låntager")
    if search:
        search = search.lower()
        loans = [
            loan
            for loan in loans
            if search in loan.item_name.lower() or search in loan.borrower_name.lower()
        ]

    if not loans:
        st.info("Ingen udlån matcher søgningen.")
        return

    for loan in loans:
        if loan.id is None:
            continue

        status = (
            "Returneret"
            if loan.status == "returneret"
            else "Forsinket"
            if is_overdue(loan)
            else "Aktiv"
        )
        with st.expander(f"{loan.item_name} – {loan.borrower_name} – {status}"):
            st.write(f"Udlånsdato: {loan.loan_date.strftime('%d-%m-%Y')}")
            st.write(f"Forventet returnering: {loan.expected_return_date.strftime('%d-%m-%Y')}")
            st.write(f"Værdi: {format_price(loan.estimated_value)}")
            st.write(f"Prioritet: {loan.priority}")
            st.write(f"Status: {status}")
            if loan.notes:
                st.write(f"Noter: {loan.notes}")

            if loan.status == "aktiv":
                return_date = st.date_input(
                    "Returneringsdato",
                    value=date.today(),
                    format="DD-MM-YYYY",
                    key=f"return_{loan.id}",
                )
                if st.button("Markér som returneret", key=f"do_return_{loan.id}"):
                    if return_date < loan.loan_date:
                        st.error("Returneringsdatoen må ikke være før udlånsdatoen.")
                    else:
                        try:
                            database.return_loan(loan.id, return_date)
                            st.success("Udlånet er returneret.")
                            st.rerun()
                        except DatabaseError as error:
                            st.error(str(error))

            with st.form(f"edit_{loan.id}"):
                item_name = st.text_input("Genstand", value=loan.item_name)
                borrower_name = st.text_input("Låntager", value=loan.borrower_name)
                loan_date = st.date_input(
                    "Udlånsdato",
                    value=loan.loan_date,
                    format="DD-MM-YYYY",
                    key=f"loan_date_{loan.id}",
                )
                expected_date = st.date_input(
                    "Forventet returnering",
                    value=loan.expected_return_date,
                    format="DD-MM-YYYY",
                    key=f"expected_{loan.id}",
                )
                value = st.number_input(
                    "Værdi i kr.",
                    min_value=0.0,
                    value=float(loan.estimated_value),
                    step=50.0,
                    key=f"value_{loan.id}",
                )
                priority_index = VALID_PRIORITIES.index(loan.priority)
                priority = st.selectbox(
                    "Prioritet",
                    VALID_PRIORITIES,
                    index=priority_index,
                    key=f"priority_{loan.id}",
                )
                notes = st.text_area("Noter", value=loan.notes, key=f"notes_{loan.id}")
                edited = st.form_submit_button("Gem ændringer")

            if edited:
                try:
                    updated = make_loan(
                        item_name,
                        borrower_name,
                        loan_date,
                        expected_date,
                        value,
                        priority,
                        notes,
                    )
                    updated.id = loan.id
                    updated.status = loan.status
                    updated.actual_return_date = loan.actual_return_date
                    updated.created_at = loan.created_at
                    database.update_loan(updated)
                    st.success("Ændringerne blev gemt.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
                except DatabaseError as error:
                    st.error(str(error))

            confirmed = st.checkbox("Bekræft sletning", key=f"confirm_{loan.id}")
            if st.button("Slet", key=f"delete_{loan.id}", disabled=not confirmed):
                try:
                    database.delete_loan(loan.id)
                    st.success("Udlånet blev slettet.")
                    st.rerun()
                except DatabaseError as error:
                    st.error(str(error))


def main() -> None:
    st.set_page_config(page_title="BorrowBack", layout="wide")
    st.sidebar.title("BorrowBack")
    page = st.sidebar.radio(
        "Navigation",
        ("Oversigt", "Opret udlån", "Alle udlån"),
    )

    try:
        database = get_database()
        if page == "Oversigt":
            show_dashboard(database)
        elif page == "Opret udlån":
            show_create(database)
        else:
            show_loans(database)
    except DatabaseError as error:
        st.error(str(error))


if __name__ == "__main__":
    main()
