"""Service layer for generating safe CSV expense reports."""

import csv
import io
from datetime import date

from sqlalchemy.orm import Session

from app.services import expense_service

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _sanitize_csv_cell(value: str | None) -> str:
    """Prevent CSV formula injection when reports are opened in Excel or Sheets."""
    text = str(value or "")
    if text and text[0] in _FORMULA_PREFIXES:
        return f"'{text}"
    return text


def generate_expenses_csv(
    db: Session,
    user_id: int,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> str:
    """Build a UTF-8 CSV string containing only the authenticated user's expenses."""
    expenses = expense_service.list_expenses(
        db=db,
        user_id=user_id,
        category=category,
        start_date=start_date,
        end_date=end_date,
        sort_by="date_desc",
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        ["ID", "Title", "Category", "Amount (INR)", "Date", "Description", "Created At"]
    )

    for exp in expenses:
        writer.writerow(
            [
                exp.id,
                _sanitize_csv_cell(exp.title),
                _sanitize_csv_cell(exp.category),
                f"{float(exp.amount):.2f}",
                exp.expense_date.isoformat(),
                _sanitize_csv_cell(exp.description),
                exp.created_at.isoformat() if exp.created_at else "",
            ]
        )

    return buffer.getvalue()
