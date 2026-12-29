"""Service layer computing real spending analytics from SQLite records."""

import calendar
from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.expense import Expense

SHORT_MONTHS = (
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)


def _month_bounds(year: int, month: int) -> tuple[date, date]:
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def _to_amount(value: Decimal | float | int | None) -> float:
    return round(float(Decimal(str(value or 0))), 2)


def get_monthly_analytics(db: Session, user_id: int, year: int) -> dict:
    """Return 12-month spending totals for a user in the requested year."""
    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)

    expenses = (
        db.query(Expense)
        .filter(
            Expense.user_id == user_id,
            Expense.expense_date >= start_date,
            Expense.expense_date <= end_date,
        )
        .all()
    )

    monthly_totals: dict[int, Decimal] = defaultdict(lambda: Decimal("0.00"))
    monthly_counts: dict[int, int] = defaultdict(int)

    for exp in expenses:
        m = exp.expense_date.month
        monthly_totals[m] += Decimal(str(exp.amount))
        monthly_counts[m] += 1

    items = [
        {
            "month": m,
            "year": year,
            "label": f"{SHORT_MONTHS[m - 1]} {year}",
            "total": _to_amount(monthly_totals[m]),
            "count": monthly_counts[m],
        }
        for m in range(1, 13)
    ]
    year_total = _to_amount(sum(monthly_totals.values(), Decimal("0.00")))

    return {
        "year": year,
        "year_total": year_total,
        "has_data": len(expenses) > 0,
        "items": items,
    }


def get_category_analytics(
    db: Session,
    user_id: int,
    month: int | None = None,
    year: int | None = None,
) -> dict:
    """Return category-wise spending totals sorted from highest to lowest."""
    query = db.query(Expense).filter(Expense.user_id == user_id)

    if year is not None and month is not None:
        start_date, end_date = _month_bounds(year, month)
        query = query.filter(
            Expense.expense_date >= start_date,
            Expense.expense_date <= end_date,
        )
    elif year is not None:
        query = query.filter(
            Expense.expense_date >= date(year, 1, 1),
            Expense.expense_date <= date(year, 12, 31),
        )

    expenses = query.all()

    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    category_counts: dict[str, int] = defaultdict(int)
    grand_total = Decimal("0.00")

    for exp in expenses:
        amt = Decimal(str(exp.amount))
        category_totals[exp.category] += amt
        category_counts[exp.category] += 1
        grand_total += amt

    items = []
    for category, total in sorted(
        category_totals.items(),
        key=lambda pair: pair[1],
        reverse=True,
    ):
        pct = round(float((total / grand_total) * 100), 1) if grand_total > 0 else 0.0
        items.append(
            {
                "category": category,
                "total": _to_amount(total),
                "count": category_counts[category],
                "percentage": pct,
            }
        )

    return {
        "month": month,
        "year": year,
        "total_spent": _to_amount(grand_total),
        "has_data": len(items) > 0,
        "items": items,
    }


def get_dashboard_summary(
    db: Session,
    user_id: int,
    month: int,
    year: int,
) -> dict:
    """Compute top-level KPI summary for the authenticated user's dashboard."""
    start_date, end_date = _month_bounds(year, month)

    expenses = (
        db.query(Expense)
        .filter(
            Expense.user_id == user_id,
            Expense.expense_date >= start_date,
            Expense.expense_date <= end_date,
        )
        .all()
    )

    total_decimal = sum((Decimal(str(exp.amount)) for exp in expenses), Decimal("0.00"))
    total_spent = _to_amount(total_decimal)
    transaction_count = len(expenses)

    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for exp in expenses:
        category_totals[exp.category] += Decimal(str(exp.amount))

    highest_category: str | None = None
    highest_amount = 0.0
    if category_totals:
        top_cat, top_val = max(category_totals.items(), key=lambda pair: pair[1])
        highest_category = top_cat
        highest_amount = _to_amount(top_val)

    budget = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.month == month,
            Budget.year == year,
        )
        .first()
    )

    monthly_budget: float | None = None
    remaining_budget: float | None = None
    utilization_percent = 0.0
    warning_level = "none"
    warning_message = ""

    if budget is not None:
        monthly_budget = _to_amount(budget.monthly_limit)
        remaining_budget = round(monthly_budget - total_spent, 2)
        utilization_percent = (
            round((total_spent / monthly_budget) * 100, 1)
            if monthly_budget > 0
            else 0.0
        )
        if utilization_percent >= 100:
            warning_level = "exceeded"
            overspent = round(total_spent - monthly_budget, 2)
            warning_message = (
                f"Budget exceeded! You have overspent by ₹{overspent:,.2f} this month."
            )
        elif utilization_percent >= 80:
            warning_level = "warning"
            warning_message = (
                f"Heads up: You have used {utilization_percent:.1f}% of your monthly budget."
            )
        else:
            warning_level = "safe"

    return {
        "month": month,
        "year": year,
        "total_monthly_expenses": total_spent,
        "monthly_budget": monthly_budget,
        "remaining_monthly_budget": remaining_budget,
        "utilization_percent": utilization_percent,
        "warning_level": warning_level,
        "warning_message": warning_message,
        "transaction_count": transaction_count,
        "highest_spending_category": highest_category,
        "highest_spending_amount": highest_amount,
    }
