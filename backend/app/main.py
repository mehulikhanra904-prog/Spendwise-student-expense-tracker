"""FastAPI application entry point for SpendWise."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.database import get_db, init_db
from app.routes import (
    analytics_router,
    auth_router,
    budget_router,
    expenses_router,
    reports_router,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create SQLite tables on application startup."""
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "REST API for SpendWise – Smart Student Expense Tracker. "
        "Track daily expenses, manage monthly budgets, view analytics, and export CSV reports."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(expenses_router)
app.include_router(budget_router)
app.include_router(analytics_router)
app.include_router(reports_router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return clean JSON instead of leaking internal stack traces to clients."""
    detail = (
        f"Internal server error: {exc}"
        if settings.debug and settings.app_env == "development"
        else "An unexpected server error occurred. Please try again later."
    )
    return JSONResponse(status_code=500, content={"detail": detail})


@app.get("/api", tags=["Health"])
def read_root() -> dict:
    """Basic API welcome endpoint."""
    return {
        "app": settings.app_name,
        "tagline": "Track Smart. Spend Better. Save More.",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)) -> dict:
    """Health check endpoint verifying server startup and SQLite connectivity."""
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "database": "connected",
        "environment": settings.app_env,
        "jwt_configured": settings.is_jwt_secret_configured,
    }


# Serve the SpendWise frontend from the same origin (must be mounted last so /api/* and /docs take priority)
FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
