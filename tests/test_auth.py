from datetime import datetime, timedelta, timezone

import jwt
import pytest

from config import settings
from security import ALGORITHM

def test_register_success(client):
    r = client.post(
        "/auth/register", json={"email": "a@example.com", "password": "correct-horse-battery"})
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "a@example.com"
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_email_is_409(client):
    payload = {"email": "a@example.com", "password": "correct-horse-battery"}
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register",
                    json={**payload, "email": "A@Example.com"})
    assert r.status_code == 409


def test_register_5_char_password_is_422(client):
    payload = {"email": "b@example.com", "password": "12345"}
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 422


def test_register_too_small_username_is_422(client):
    payload = {"email": "a.s", "password": "correct-password"}
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 422


def test_login_success(client):
    creds = {"email": "a@example.com", "password": "correct-horse-battery"}
    client.post("/auth/register", json=creds)

    r = client.post(
        "/auth/login",
        data={"username": creds["email"], "password": creds["password"]},
    )

    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert "password" not in body
    assert "hashed_password" not in body


def test_login_wrong_password_and_unknown_email(client):
    client.post(
        "/auth/register",
        json={"email": "a@example.com", "password": "correct-horse-battery"},
    )

    wrong_pw = client.post(
        "/auth/login", data={"username": "a@example.com", "password": "wrong-password"}
    )
    unknown = client.post(
        "/auth/login",
        data={"username": "nobody@example.com", "password": "correct-horse-battery"},
    )

    assert wrong_pw.status_code == unknown.status_code == 401
    assert wrong_pw.json() == unknown.json()


def test_me_without_token_is_401(client):
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_me_with_token_success(client, make_headers):
    headers = make_headers("a@example.com")

    r = client.get("/auth/me", headers=headers)

    assert r.status_code == 200
    assert r.json()["email"] == "a@example.com"


def test_me_changed_token_is_401(client, make_headers):
    token = make_headers("a@example.com")["Authorization"].split()[1]

    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token[:-1]}"})

    assert r.status_code == 401



@pytest.mark.parametrize(
    "delta, expected",
    [(timedelta(minutes=5), 200), (timedelta(minutes=-5), 401)],
)
def test_me_token_expiry(client, delta, expected):
    r = client.post(
        "/auth/register",
        json={"email": "a@example.com", "password": "correct-horse-battery"},
    )
    user_id = r.json()["id"]
    payload = {"sub": str(user_id), "exp": datetime.now(timezone.utc) + delta}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)

    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert r.status_code == expected
