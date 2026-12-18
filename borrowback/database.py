import sqlite3
from datetime import date, datetime
from pathlib import Path

from .models import Loan


class DatabaseError(Exception):
    """Fejl ved en databaseoperation."""


class LoanDatabase:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        parent = Path(database_path).parent
        parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        try:
            with self.connect() as connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS loans (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item_name TEXT NOT NULL,
                        borrower_name TEXT NOT NULL,
                        loan_date TEXT NOT NULL,
                        expected_return_date TEXT NOT NULL,
                        actual_return_date TEXT,
                        estimated_value REAL NOT NULL CHECK (estimated_value >= 0),
                        priority TEXT NOT NULL CHECK (priority IN ('Lav', 'Normal', 'Høj')),
                        notes TEXT NOT NULL DEFAULT '',
                        status TEXT NOT NULL CHECK (status IN ('aktiv', 'returneret')),
                        created_at TEXT NOT NULL
                    )
                    """
                )
        except sqlite3.Error as error:
            raise DatabaseError("Databasen kunne ikke oprettes.") from error

    @staticmethod
    def _row_to_loan(row: sqlite3.Row) -> Loan:
        return Loan(
            id=row["id"],
            item_name=row["item_name"],
            borrower_name=row["borrower_name"],
            loan_date=date.fromisoformat(row["loan_date"]),
            expected_return_date=date.fromisoformat(row["expected_return_date"]),
            actual_return_date=(
                date.fromisoformat(row["actual_return_date"]) if row["actual_return_date"] else None
            ),
            estimated_value=float(row["estimated_value"]),
            priority=row["priority"],
            notes=row["notes"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def create_loan(self, loan: Loan) -> int:
        try:
            with self.connect() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO loans (
                        item_name, borrower_name, loan_date, expected_return_date,
                        actual_return_date, estimated_value, priority, notes, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        loan.item_name,
                        loan.borrower_name,
                        loan.loan_date.isoformat(),
                        loan.expected_return_date.isoformat(),
                        loan.actual_return_date.isoformat() if loan.actual_return_date else None,
                        loan.estimated_value,
                        loan.priority,
                        loan.notes,
                        loan.status,
                        (loan.created_at or datetime.now()).isoformat(),
                    ),
                )
                return int(cursor.lastrowid)
        except sqlite3.Error as error:
            raise DatabaseError("Udlånet kunne ikke gemmes.") from error

    def get_loan(self, loan_id: int) -> Loan | None:
        try:
            with self.connect() as connection:
                row = connection.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
                return self._row_to_loan(row) if row else None
        except sqlite3.Error as error:
            raise DatabaseError("Udlånet kunne ikke hentes.") from error

    def get_loans(self, status: str | None = None) -> list[Loan]:
        try:
            with self.connect() as connection:
                if status:
                    rows = connection.execute(
                        "SELECT * FROM loans WHERE status = ? ORDER BY loan_date DESC",
                        (status,),
                    ).fetchall()
                else:
                    rows = connection.execute(
                        "SELECT * FROM loans ORDER BY loan_date DESC"
                    ).fetchall()
                return [self._row_to_loan(row) for row in rows]
        except sqlite3.Error as error:
            raise DatabaseError("Udlånene kunne ikke hentes.") from error

    def update_loan(self, loan: Loan) -> None:
        if loan.id is None:
            raise ValueError("Udlånet har ikke noget id.")
        try:
            with self.connect() as connection:
                connection.execute(
                    """
                    UPDATE loans SET
                        item_name = ?, borrower_name = ?, loan_date = ?,
                        expected_return_date = ?, actual_return_date = ?, estimated_value = ?,
                        priority = ?, notes = ?, status = ?
                    WHERE id = ?
                    """,
                    (
                        loan.item_name,
                        loan.borrower_name,
                        loan.loan_date.isoformat(),
                        loan.expected_return_date.isoformat(),
                        loan.actual_return_date.isoformat() if loan.actual_return_date else None,
                        loan.estimated_value,
                        loan.priority,
                        loan.notes,
                        loan.status,
                        loan.id,
                    ),
                )
        except sqlite3.Error as error:
            raise DatabaseError("Udlånet kunne ikke opdateres.") from error

    def return_loan(self, loan_id: int, return_date) -> None:
        try:
            with self.connect() as connection:
                cursor = connection.execute(
                    """
                    UPDATE loans
                    SET status = 'returneret', actual_return_date = ?
                    WHERE id = ? AND status = 'aktiv'
                    """,
                    (return_date.isoformat(), loan_id),
                )
                if cursor.rowcount == 0:
                    raise DatabaseError("Udlånet findes ikke eller er allerede returneret.")
        except sqlite3.Error as error:
            raise DatabaseError("Udlånet kunne ikke returneres.") from error

    def delete_loan(self, loan_id: int) -> None:
        try:
            with self.connect() as connection:
                connection.execute("DELETE FROM loans WHERE id = ?", (loan_id,))
        except sqlite3.Error as error:
            raise DatabaseError("Udlånet kunne ikke slettes.") from error
