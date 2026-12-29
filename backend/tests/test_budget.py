"""Automated tests for monthly budget management endpoints (/api/budget)."""

import os
import tempfile
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database.database import Base, get_db
from app.main import app


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-at-least-32-chars-long")
    get_settings.cache_clear()

    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    test_engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
        future=True,
    )

    @event.listens_for(Engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
        future=True,
    )
    Base.metadata.create_all(bind=test_engine)

    def _override_get_db() -> Generator:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()
    get_settings.cache_clear()
    if os.path.exists(db_path):
        os.remove(db_path)


def _auth_headers(client: TestClient, name: str, email: str) -> dict[str, str]:
    res = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": "Password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_budget_requires_auth(client: TestClient) -> None:
    assert client.get("/api/budget").status_code == 401
    assert (
        client.post(
            "/api/budget",
            json={"monthly_limit": 8000, "month": 12, "year": 2026},
        ).status_code
        == 401
    )


def test_create_duplicate_and_validate_budget(client: TestClient) -> None:
    headers = _auth_headers(client, "Riya", "riya@college.edu")

    created = client.post(
        "/api/budget",
        headers=headers,
        json={"monthly_limit": 8000, "month": 12, "year": 2026},
    )
    assert created.status_code == 201
    data = created.json()
    assert data["monthly_limit"] == 8000.0
    assert data["remaining_balance"] == 8000.0
    assert data["utilization_percent"] == 0.0
    assert data["warning_level"] == "safe"

    # Duplicate for same user/month/year
    dup = client.post(
        "/api/budget",
        headers=headers,
        json={"monthly_limit": 9000, "month": 12, "year": 2026},
    )
    assert dup.status_code == 409

    # Invalid values
    assert (
        client.post(
            "/api/budget",
            headers=headers,
            json={"monthly_limit": 0, "month": 12, "year": 2026},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/budget",
            headers=headers,
            json={"monthly_limit": 5000, "month": 13, "year": 2026},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/budget",
            headers=headers,
            json={"monthly_limit": 5000, "month": 1, "year": 1995},
        ).status_code
        == 422
    )


def test_budget_utilization_warnings_and_update(client: TestClient) -> None:
    headers = _auth_headers(client, "Arjun", "arjun@college.edu")

    budget = client.post(
        "/api/budget",
        headers=headers,
        json={"monthly_limit": 1000, "month": 12, "year": 2026},
    ).json()
    budget_id = budget["id"]

    # Add ₹850 expense -> 85% utilization -> warning
    assert (
        client.post(
            "/api/expenses",
            headers=headers,
            json={
                "title": "Books",
                "amount": 850,
                "category": "Books & Academics",
                "expense_date": "2026-12-05",
            },
        ).status_code
        == 201
    )

    overview_warn = client.get("/api/budget?month=12&year=2026", headers=headers).json()
    assert overview_warn["total_spent"] == 850.0
    assert overview_warn["active_budget"]["remaining_balance"] == 150.0
    assert overview_warn["active_budget"]["utilization_percent"] == 85.0
    assert overview_warn["active_budget"]["warning_level"] == "warning"

    # Add ₹250 more -> ₹1100 spent (110%) -> exceeded
    assert (
        client.post(
            "/api/expenses",
            headers=headers,
            json={
                "title": "Dinner",
                "amount": 250,
                "category": "Food & Mess",
                "expense_date": "2026-12-10",
            },
        ).status_code
        == 201
    )

    overview_over = client.get("/api/budget?month=12&year=2026", headers=headers).json()
    assert overview_over["active_budget"]["total_spent"] == 1100.0
    assert overview_over["active_budget"]["remaining_balance"] == -100.0
    assert overview_over["active_budget"]["utilization_percent"] == 110.0
    assert overview_over["active_budget"]["warning_level"] == "exceeded"

    # Raise budget to ₹2000 -> 55% -> safe
    updated = client.put(
        f"/api/budget/{budget_id}",
        headers=headers,
        json={"monthly_limit": 2000},
    )
    assert updated.status_code == 200
    assert updated.json()["monthly_limit"] == 2000.0
    assert updated.json()["remaining_balance"] == 900.0
    assert updated.json()["utilization_percent"] == 55.0
    assert updated.json()["warning_level"] == "safe"

    # Unconfigured month still reports ₹0 spent and active_budget=None
    other_month = client.get("/api/budget?month=1&year=2026", headers=headers).json()
    assert other_month["active_budget"] is None
    assert other_month["total_spent"] == 0.0
    assert len(other_month["budgets"]) == 1


def test_budget_user_isolation(client: TestClient) -> None:
    user_a = _auth_headers(client, "User A", "ua@college.edu")
    user_b = _auth_headers(client, "User B", "ub@college.edu")

    budget_id = client.post(
        "/api/budget",
        headers=user_a,
        json={"monthly_limit": 5000, "month": 12, "year": 2026},
    ).json()["id"]

    # User B cannot see or edit User A's budget
    b_overview = client.get("/api/budget?month=12&year=2026", headers=user_b).json()
    assert b_overview["active_budget"] is None
    assert b_overview["budgets"] == []
    assert (
        client.put(
            f"/api/budget/{budget_id}",
            headers=user_b,
            json={"monthly_limit": 100},
        ).status_code
        == 404
    )


def test_analytics_monthly_category_and_summary(client: TestClient) -> None:
    headers = _auth_headers(client, "Sneha", "sneha@college.edu")
    other_user = _auth_headers(client, "Other", "other@college.edu")

    # Seed budget and expenses across months/categories
    assert (
        client.post(
            "/api/budget",
            headers=headers,
            json={"monthly_limit": 1000, "month": 12, "year": 2026},
        ).status_code
        == 201
    )
    for payload in [
        {
            "title": "Train Ticket",
            "amount": 300,
            "category": "Transport",
            "expense_date": "2026-11-15",
        },
        {
            "title": "Hostel Mess",
            "amount": 600,
            "category": "Food & Mess",
            "expense_date": "2026-12-03",
        },
        {
            "title": "Snacks",
            "amount": 250,
            "category": "Food & Mess",
            "expense_date": "2026-12-10",
        },
        {
            "title": "Notebook",
            "amount": 150,
            "category": "Books & Academics",
            "expense_date": "2026-12-12",
        },
    ]:
        assert client.post("/api/expenses", headers=headers, json=payload).status_code == 201

    # Add another user's expense to verify analytics isolation
    assert (
        client.post(
            "/api/expenses",
            headers=other_user,
            json={
                "title": "Private Laptop",
                "amount": 50000,
                "category": "Shopping",
                "expense_date": "2026-12-10",
            },
        ).status_code
        == 201
    )

    # Monthly analytics
    monthly = client.get("/api/analytics/monthly?year=2026", headers=headers)
    assert monthly.status_code == 200
    m_data = monthly.json()
    assert m_data["has_data"] is True
    assert m_data["year_total"] == 1300.0
    assert len(m_data["items"]) == 12
    assert m_data["items"][10]["total"] == 300.0  # Nov
    assert m_data["items"][11]["total"] == 1000.0  # Dec

    # Category analytics for Dec 2026
    cat = client.get("/api/analytics/category?month=12&year=2026", headers=headers)
    assert cat.status_code == 200
    c_data = cat.json()
    assert c_data["total_spent"] == 1000.0
    assert c_data["items"][0]["category"] == "Food & Mess"
    assert c_data["items"][0]["total"] == 850.0
    assert c_data["items"][0]["percentage"] == 85.0
    assert c_data["items"][1]["category"] == "Books & Academics"

    # Dashboard summary for Dec 2026
    summary = client.get("/api/analytics/summary?month=12&year=2026", headers=headers)
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["total_monthly_expenses"] == 1000.0
    assert s_data["monthly_budget"] == 1000.0
    assert s_data["remaining_monthly_budget"] == 0.0
    assert s_data["utilization_percent"] == 100.0
    assert s_data["warning_level"] == "exceeded"
    assert s_data["transaction_count"] == 3
    assert s_data["highest_spending_category"] == "Food & Mess"
    assert s_data["highest_spending_amount"] == 850.0


def test_export_csv_report_and_formula_safety(client: TestClient) -> None:
    assert client.get("/api/reports/export-csv").status_code == 401

    headers = _auth_headers(client, "Dev", "dev@college.edu")
    client.post(
        "/api/expenses",
        headers=headers,
        json={
            "title": "=SUM(A1:A2)",
            "amount": 125.5,
            "category": "Food & Mess",
            "description": "Formula safety test",
            "expense_date": "2026-12-15",
        },
    )

    res = client.get("/api/reports/export-csv", headers=headers)
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "attachment; filename=" in res.headers["content-disposition"]
    body = res.text
    assert "ID,Title,Category,Amount (INR),Date,Description,Created At" in body
    assert "'=SUM(A1:A2)" in body
    assert "125.50" in body
