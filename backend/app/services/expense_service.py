"""Service layer containing CRUD and query logic for student expenses."""

from datetime import date
from typing import Literal

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.schemas.expense_schema import ExpenseCreateRequest, ExpenseUpdateRequest

SortOption = Literal["date_desc", "date_asc", "amount_desc", "amount_asc"]


def create_expense(
    db: Session,
    user_id: int,
    payload: ExpenseCreateRequest,
) -> Expense:
    """Persist a new expense record owned by the given user."""
    expense = Expense(
        user_id=user_id,
        title=payload.title,
        amount=payload.amount,
        category=payload.category,
        description=payload.description or "",
        expense_date=payload.expense_date,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def list_expenses(
    db: Session,
    user_id: int,
    search: str | None = None,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    sort_by: SortOption = "date_desc",
    limit: int | None = None,
) -> list[Expense]:
    """Return expenses belonging to user_id with optional filtering and sorting."""
    query = db.query(Expense).filter(Expense.user_id == user_id)

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Expense.title.ilike(pattern),
                Expense.description.ilike(pattern),
            )
        )

    if category and category.strip():
        query = query.filter(Expense.category == category.strip())

    if start_date is not None:
        query = query.filter(Expense.expense_date >= start_date)

    if end_date is not None:
        query = query.filter(Expense.expense_date <= end_date)

    if sort_by == "date_asc":
        query = query.order_by(Expense.expense_date.asc(), Expense.id.asc())
    elif sort_by == "amount_desc":
        query = query.order_by(Expense.amount.desc(), Expense.expense_date.desc())
    elif sort_by == "amount_asc":
        query = query.order_by(Expense.amount.asc(), Expense.expense_date.desc())
    else:
        query = query.order_by(Expense.expense_date.desc(), Expense.id.desc())

    if limit is not None:
        query = query.limit(limit)

    return query.all()


def get_user_expense(
    db: Session,
    user_id: int,
    expense_id: int,
) -> Expense | None:
    """Fetch a single expense only if it belongs to the specified user."""
    return (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.user_id == user_id)
        .first()
    )


def update_expense(
    db: Session,
    expense: Expense,
    payload: ExpenseUpdateRequest,
) -> Expense:
    """Apply validated updates to an existing expense record."""
    expense.title = payload.title
    expense.amount = payload.amount
    expense.category = payload.category
    expense.description = payload.description or ""
    expense.expense_date = payload.expense_date

    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense: Expense) -> None:
    """Delete an existing expense record."""
    db.delete(expense)
    db.commit()
