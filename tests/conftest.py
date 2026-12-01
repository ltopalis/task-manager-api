import os


os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:dev@localhost:5432/tasks_test",
)
os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from database import Base, engine
from main import app

@pytest.fixture(scope="session", autouse=True)
def create_schema():
    assert engine.url.database.endswith("_test"), "Tests must use a *_test database"
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield

@pytest.fixture(autouse=True)
def clean_db():
    yield
    tables = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def make_headers(client):
    def _make(email="a@example.com", password="correct-horse-battery"):
        client.post("/auth/register", json={"email": email, "password": password})
        r = client.post("/auth/login", data={"username": email, "password": password})
        return {"Authorization": f"Bearer {r.json()["access_token"]}"}

    return _make