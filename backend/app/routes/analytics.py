"""Authenticated REST endpoints for analytics charts and CSV report export."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.routes.auth import get_current_user
from app.services import analytics_service, report_service

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])
reports_router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get(
    "/monthly",
    status_code=status.HTTP_200_OK,
    summary="Get monthly spending totals for bar chart",
)
def get_monthly_expenses(
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Return 12-month expense totals for the authenticated user."""
    selected_year = year if year is not None else date.today().year
    return analytics_service.get_monthly_analytics(db, current_user.id, selected_year)


@router.get(
    "/category",
    status_code=status.HTTP_200_OK,
    summary="Get category-wise spending breakdown for doughnut chart",
)
def get_category_expenses(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Return category totals and percentages for the authenticated user."""
    if month is not None and year is None:
        year = date.today().year
    return analytics_service.get_category_analytics(db, current_user.id, month, year)


@router.get(
    "/summary",
    status_code=status.HTTP_200_OK,
    summary="Get dashboard KPI summary for a month",
)
def get_summary(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Return monthly KPIs: total spent, remaining budget, count, and top category."""
    today = date.today()
    selected_month = month if month is not None else today.month
    selected_year = year if year is not None else today.year
    return analytics_service.get_dashboard_summary(
        db, current_user.id, selected_month, selected_year
    )


@reports_router.get(
    "/export-csv",
    status_code=status.HTTP_200_OK,
    summary="Download expenses as a CSV report",
)
def export_expenses_csv(
    category: str | None = Query(default=None, max_length=50),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Stream the authenticated user's expenses as a downloadable CSV file."""
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be later than end_date.",
        )

    csv_content = report_service.generate_expenses_csv(
        db=db,
        user_id=current_user.id,
        category=category,
        start_date=start_date,
        end_date=end_date,
    )
    filename = f"spendwise_expenses_{date.today().isoformat()}.csv"

    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
