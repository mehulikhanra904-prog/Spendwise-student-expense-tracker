"""Automated tests for expense CRUD, filtering, sorting, and user isolation."""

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


def _register_and_auth_headers(
    client: TestClient,
    name: str,
    email: str,
    password: str = "Password123",
) -> dict[str, str]:
    response = client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert response.status_code == 201
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_expenses_require_authentication(client: TestClient) -> None:
    assert client.get("/api/expenses").status_code == 401
    assert (
        client.post(
            "/api/expenses",
            json={
                "title": "Tea",
                "amount": 20,
                "category": "Food & Mess",
                "expense_date": "2026-12-29",
            },
        ).status_code
        == 401
    )


def test_expense_crud_lifecycle(client: TestClient) -> None:
    headers = _register_and_auth_headers(client, "Ananya", "ananya@college.edu")

    # Create
    created = client.post(
        "/api/expenses",
        headers=headers,
        json={
            "title": "  Mess Lunch  ",
            "amount": 120.555,
            "category": "Food & Mess",
            "description": "Campus dining hall",
            "expense_date": "2026-12-10",
        },
    )
    assert created.status_code == 201
    item = created.json()
    expense_id = item["id"]
    assert item["title"] == "Mess Lunch"
    assert item["amount"] == 120.56
    assert item["category"] == "Food & Mess"
    assert item["expense_date"] == "2026-12-10"

    # Read single
    fetched = client.get(f"/api/expenses/{expense_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Mess Lunch"

    # Update
    updated = client.put(
        f"/api/expenses/{expense_id}",
        headers=headers,
        json={
            "title": "Mess Lunch + Juice",
            "amount": 160.0,
            "category": "Food & Mess",
            "description": "Updated bill",
            "expense_date": "2026-12-11",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Mess Lunch + Juice"
    assert updated.json()["amount"] == 160.0
    assert updated.json()["expense_date"] == "2026-12-11"

    # Delete
    deleted = client.delete(f"/api/expenses/{expense_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/expenses/{expense_id}", headers=headers).status_code == 404


def test_expense_validation_errors(client: TestClient) -> None:
    headers = _register_and_auth_headers(client, "Vikram", "vikram@college.edu")

    bad_amount = client.post(
        "/api/expenses",
        headers=headers,
        json={
            "title": "Snack",
            "amount": -50,
            "category": "Food & Mess",
            "expense_date": "2026-12-29",
        },
    )
    assert bad_amount.status_code == 422

    bad_category = client.post(
        "/api/expenses",
        headers=headers,
        json={
            "title": "Snack",
            "amount": 50,
            "category": "Unknown Category",
            "expense_date": "2026-12-29",
        },
    )
    assert bad_category.status_code == 422

    bad_range = client.get(
        "/api/expenses?start_date=2026-12-20&end_date=2026-12-01",
        headers=headers,
    )
    assert bad_range.status_code == 400


def test_expense_search_filter_sort_and_limit(client: TestClient) -> None:
    headers = _register_and_auth_headers(client, "Meera", "meera@college.edu")
    rows = [
        {
            "title": "Metro Pass",
            "amount": 500,
            "category": "Transport",
            "description": "Monthly commute card",
            "expense_date": "2026-12-01",
        },
        {
            "title": "Python Textbook",
            "amount": 850,
            "category": "Books & Academics",
            "description": "Semester 3 reference",
            "expense_date": "2026-12-05",
        },
        {
            "title": "Canteen Coffee",
            "amount": 60,
            "category": "Food & Mess",
            "description": "Morning study coffee",
            "expense_date": "2026-12-12",
        },
    ]
    for row in rows:
        assert client.post("/api/expenses", headers=headers, json=row).status_code == 201

    # Search in title/description
    search_res = client.get("/api/expenses?search=study", headers=headers)
    assert search_res.status_code == 200
    assert [r["title"] for r in search_res.json()] == ["Canteen Coffee"]

    # Category filter
    cat_res = client.get("/api/expenses?category=Transport", headers=headers)
    assert cat_res.status_code == 200
    assert [r["title"] for r in cat_res.json()] == ["Metro Pass"]

    # Date filter
    date_res = client.get(
        "/api/expenses?start_date=2026-12-02&end_date=2026-12-10",
        headers=headers,
    )
    assert date_res.status_code == 200
    assert [r["title"] for r in date_res.json()] == ["Python Textbook"]

    # Sort amount descending
    high_res = client.get("/api/expenses?sort_by=amount_desc", headers=headers)
    assert high_res.status_code == 200
    assert [r["amount"] for r in high_res.json()] == [850.0, 500.0, 60.0]

    # Sort amount ascending
    low_res = client.get("/api/expenses?sort_by=amount_asc", headers=headers)
    assert low_res.status_code == 200
    assert [r["amount"] for r in low_res.json()] == [60.0, 500.0, 850.0]

    # Limit
    limit_res = client.get("/api/expenses?sort_by=date_desc&limit=2", headers=headers)
    assert limit_res.status_code == 200
    assert len(limit_res.json()) == 2
    assert limit_res.json()[0]["title"] == "Canteen Coffee"


def test_users_cannot_access_each_others_expenses(client: TestClient) -> None:
    user_a = _register_and_auth_headers(client, "User A", "a@college.edu")
    user_b = _register_and_auth_headers(client, "User B", "b@college.edu")

    created = client.post(
        "/api/expenses",
        headers=user_a,
        json={
            "title": "Private Hostel Fee",
            "amount": 5000,
            "category": "Hostel & Rent",
            "expense_date": "2026-12-01",
        },
    )
    assert created.status_code == 201
    expense_id = created.json()["id"]

    # User B cannot see, fetch, edit, or delete User A's expense
    assert client.get("/api/expenses", headers=user_b).json() == []
    assert client.get(f"/api/expenses/{expense_id}", headers=user_b).status_code == 404
    assert (
        client.put(
            f"/api/expenses/{expense_id}",
            headers=user_b,
            json={
                "title": "Hacked",
                "amount": 1,
                "category": "Miscellaneous",
                "expense_date": "2026-12-01",
            },
        ).status_code
        == 404
    )
    assert client.delete(f"/api/expenses/{expense_id}", headers=user_b).status_code == 404

    # User A's record remains untouched
    still_there = client.get(f"/api/expenses/{expense_id}", headers=user_a)
    assert still_there.status_code == 200
    assert still_there.json()["title"] == "Private Hostel Fee"
    assert still_there.json()["amount"] == 5000.0
