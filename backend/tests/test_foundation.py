from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database.connection import DATABASE_URL, SessionLocal
from app.main import app


def test_uses_a_temporary_database():
    assert DATABASE_URL.endswith("test.db")


def test_health():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_foreign_keys_are_enforced():
    with SessionLocal() as session:
        assert session.scalar(text("PRAGMA foreign_keys")) == 1
