"""API route package exports."""

from app.routes.analytics import reports_router, router as analytics_router
from app.routes.auth import router as auth_router
from app.routes.budget import router as budget_router
from app.routes.expenses import router as expenses_router

__all__ = [
    "analytics_router",
    "auth_router",
    "budget_router",
    "expenses_router",
    "reports_router",
]
