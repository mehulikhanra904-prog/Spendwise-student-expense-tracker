"""Authenticated REST endpoints for monthly budget management (/api/budget)."""

import calendar
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.budget import Budget
from app.models.expense import Expense
from app.models.user import User
from app.routes.auth import get_current_user
from app.schemas.budget_schema import (
    BudgetCreateRequest,
    BudgetOverviewResponse,
    BudgetStatusResponse,
    BudgetUpdateRequest,
    WarningLevel,
)

router = APIRouter(prefix="/api/budget", tags=["Budget"])


def get_month_total_spent(db: Session, user_id: int, month: int, year: int) -> float:
    """Calculate total expenses for a user within a specific month and year."""
    last_day = calendar.monthrange(year, month)[1]
    start_date = date(year, month, 1)
    end_date = date(year, month, last_day)

    total = (
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(
            Expense.user_id == user_id,
            Expense.expense_date >= start_date,
            Expense.expense_date <= end_date,
        )
        .scalar()
    )
    return round(float(Decimal(str(total or 0))), 2)


def build_budget_status(db: Session, budget: Budget) -> BudgetStatusResponse:
    """Attach actual spending, remaining balance, utilization, and warnings."""
    limit = round(float(budget.monthly_limit), 2)
    spent = get_month_total_spent(db, budget.user_id, budget.month, budget.year)
    remaining = round(limit - spent, 2)
    utilization = round((spent / limit) * 100, 1) if limit > 0 else 0.0

    warning_level: WarningLevel
    warning_message: str
    if utilization >= 100:
        warning_level = "exceeded"
        overspent = round(spent - limit, 2)
        warning_message = (
            f"Budget exceeded! You have overspent by ₹{overspent:,.2f} this month."
        )
    elif utilization >= 80:
        warning_level = "warning"
        warning_message = (
            f"Heads up: You have used {utilization:.1f}% of your monthly budget."
        )
    else:
        warning_level = "safe"
        warning_message = ""

    return BudgetStatusResponse(
        id=budget.id,
        user_id=budget.user_id,
        monthly_limit=limit,
        month=budget.month,
        year=budget.year,
        total_spent=spent,
        remaining_balance=remaining,
        utilization_percent=utilization,
        warning_level=warning_level,
        warning_message=warning_message,
        created_at=budget.created_at,
    )


@router.post(
    "",
    response_model=BudgetStatusResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a monthly budget",
)
def create_budget(
    payload: BudgetCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetStatusResponse:
    """Set a spending limit for a specific month and year."""
    existing = (
        db.query(Budget)
        .filter(
            Budget.user_id == current_user.id,
            Budget.month == payload.month,
            Budget.year == payload.year,
        )
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"A budget for {payload.month:02d}/{payload.year} already exists. "
                f"Use PUT /api/budget/{existing.id} to update it."
            ),
        )

    budget = Budget(
        user_id=current_user.id,
        monthly_limit=payload.monthly_limit,
        month=payload.month,
        year=payload.year,
    )

    try:
        db.add(budget)
        db.commit()
        db.refresh(budget)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A budget for this month and year already exists.",
        )

    return build_budget_status(db, budget)


@router.get(
    "",
    response_model=BudgetOverviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Get active monthly budget status and saved budget history",
)
def get_budget_overview(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetOverviewResponse:
    """Return budget status for the selected month/year and all saved budgets."""
    today = date.today()
    selected_month = month if month is not None else today.month
    selected_year = year if year is not None else today.year

    saved_budgets = (
        db.query(Budget)
        .filter(Budget.user_id == current_user.id)
        .order_by(Budget.year.desc(), Budget.month.desc())
        .all()
    )

    enriched = [build_budget_status(db, item) for item in saved_budgets]
    active = next(
        (
            item
            for item in enriched
            if item.month == selected_month and item.year == selected_year
        ),
        None,
    )
    total_spent = (
        active.total_spent
        if active is not None
        else get_month_total_spent(db, current_user.id, selected_month, selected_year)
    )

    return BudgetOverviewResponse(
        selected_month=selected_month,
        selected_year=selected_year,
        total_spent=total_spent,
        active_budget=active,
        budgets=enriched,
    )


@router.put(
    "/{budget_id}",
    response_model=BudgetStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Update an existing monthly budget limit",
)
def update_budget(
    budget_id: int,
    payload: BudgetUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BudgetStatusResponse:
    """Update the monthly spending limit for a budget owned by the user."""
    budget = (
        db.query(Budget)
        .filter(Budget.id == budget_id, Budget.user_id == current_user.id)
        .first()
    )
    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found.",
        )

    budget.monthly_limit = payload.monthly_limit
    db.commit()
    db.refresh(budget)
    return build_budget_status(db, budget)
