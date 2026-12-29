"""Automated tests for authentication endpoints (/api/auth/*)."""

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


def test_register_success_and_password_not_exposed(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "name": "  Aarav Sharma  ",
            "email": "Aarav@College.EDU",
            "password": "Password123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str) and len(data["access_token"]) > 20
    assert data["user"]["name"] == "Aarav Sharma"
    assert data["user"]["email"] == "aarav@college.edu"
    assert "hashed_password" not in data["user"]
    assert "password" not in data["user"]


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    payload = {
        "name": "Priya Nair",
        "email": "priya@college.edu",
        "password": "Password123",
    }
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post(
        "/api/auth/register",
        json={**payload, "email": "PRIYA@college.edu"},
    )
    assert second.status_code == 409


def test_register_rejects_weak_password_and_bad_email(client: TestClient) -> None:
    weak = client.post(
        "/api/auth/register",
        json={
            "name": "Rohan",
            "email": "rohan@college.edu",
            "password": "short",
        },
    )
    assert weak.status_code == 422

    no_digit = client.post(
        "/api/auth/register",
        json={
            "name": "Rohan",
            "email": "rohan@college.edu",
            "password": "OnlyLettersHere",
        },
    )
    assert no_digit.status_code == 422

    bad_email = client.post(
        "/api/auth/register",
        json={
            "name": "Rohan",
            "email": "not-an-email",
            "password": "Password123",
        },
    )
    assert bad_email.status_code == 422


def test_login_success_and_wrong_credentials(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={
            "name": "Diya Patel",
            "email": "diya@college.edu",
            "password": "Password123",
        },
    )

    ok = client.post(
        "/api/auth/login",
        json={"email": "diya@college.edu", "password": "Password123"},
    )
    assert ok.status_code == 200
    assert ok.json()["user"]["email"] == "diya@college.edu"

    wrong_pw = client.post(
        "/api/auth/login",
        json={"email": "diya@college.edu", "password": "WrongPassword1"},
    )
    assert wrong_pw.status_code == 401

    unknown_user = client.post(
        "/api/auth/login",
        json={"email": "nobody@college.edu", "password": "Password123"},
    )
    assert unknown_user.status_code == 401
    # Ensure generic message avoids user enumeration
    assert wrong_pw.json()["detail"] == unknown_user.json()["detail"]


def test_me_endpoint_requires_valid_jwt(client: TestClient) -> None:
    no_token = client.get("/api/auth/me")
    assert no_token.status_code == 401

    fake_token = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert fake_token.status_code == 401

    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Kabir Verma",
            "email": "kabir@college.edu",
            "password": "Password123",
        },
    )
    token = reg.json()["access_token"]

    me = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "kabir@college.edu"
    assert me.json()["name"] == "Kabir Verma"
