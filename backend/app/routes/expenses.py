"""Authenticated REST endpoints for managing user expenses (/api/expenses)."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.routes.auth import get_current_user
from app.schemas.expense_schema import (
    ExpenseCreateRequest,
    ExpenseResponse,
    ExpenseUpdateRequest,
)
from app.services import expense_service
from app.services.expense_service import SortOption

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new expense transaction",
)
def add_expense(
    payload: ExpenseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExpenseResponse:
    """Add a new expense belonging to the authenticated user."""
    expense = expense_service.create_expense(db, current_user.id, payload)
    return ExpenseResponse.model_validate(expense)


@router.get(
    "",
    response_model=list[ExpenseResponse],
    status_code=status.HTTP_200_OK,
    summary="List, search, filter, and sort expenses",
)
def get_expenses(
    search: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=50),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    sort_by: SortOption = Query(default="date_desc"),
    limit: int | None = Query(default=None, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ExpenseResponse]:
    """Return only the authenticated user's expenses matching query filters."""
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be later than end_date.",
        )

    expenses = expense_service.list_expenses(
        db=db,
        user_id=current_user.id,
        search=search,
        category=category,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        limit=limit,
    )
    return [ExpenseResponse.model_validate(item) for item in expenses]


@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a single expense by ID",
)
def get_expense_by_id(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExpenseResponse:
    """Return a single expense owned by the authenticated user."""
    expense = expense_service.get_user_expense(db, current_user.id, expense_id)
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found.",
        )
    return ExpenseResponse.model_validate(expense)


@router.put(
    "/{expense_id}",
    response_model=ExpenseResponse,
    status_code=status.HTTP_200_OK,
    summary="Update an existing expense",
)
def edit_expense(
    expense_id: int,
    payload: ExpenseUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExpenseResponse:
    """Update an expense owned by the authenticated user."""
    expense = expense_service.get_user_expense(db, current_user.id, expense_id)
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found.",
        )
    updated = expense_service.update_expense(db, expense, payload)
    return ExpenseResponse.model_validate(updated)


@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an expense",
)
def remove_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete an expense owned by the authenticated user."""
    expense = expense_service.get_user_expense(db, current_user.id, expense_id)
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found.",
        )
    expense_service.delete_expense(db, expense)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
