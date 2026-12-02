# Task Manager API

[![CI](https://github.com/YOUR_GITHUB_USER/task-manager-api/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_GITHUB_USER/task-manager-api/actions/workflows/ci.yml)

A production-style REST API built with **FastAPI** and **PostgreSQL**: user registration and login with JWT, per-user task management, database migrations, automated tests, a Docker setup and CI.

It is a reference implementation of the kind of backend I deliver to clients: clear structure, secure defaults, tested behaviour and a one-command setup.

**Live demo:** <https://YOUR-SERVICE.onrender.com/docs>
(Hosted on a free tier: the first request after a period of inactivity can take a while while the service wakes up.)

## Features

- JWT authentication: register, login, protected endpoints (passwords hashed with Argon2)
- Task CRUD with pagination and filtering
- Strict per-user data isolation: a user can never read or modify another user's tasks
- Input validation with Pydantic and consistent error responses
- PostgreSQL with SQLAlchemy 2.0 and Alembic migrations
- 30 automated tests (pytest), run on every push by GitHub Actions
- Docker and Docker Compose: the whole stack starts with one command
- Interactive API documentation (Swagger UI) at `/docs`

## Tech stack

| Area | Tools |
|---|---|
| API | FastAPI, Pydantic v2 |
| Database | PostgreSQL 16, SQLAlchemy 2.0, Alembic |
| Auth | PyJWT, pwdlib (Argon2) |
| Testing | pytest, FastAPI TestClient |
| DevOps | Docker, Docker Compose, GitHub Actions |

## API overview

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | no | Health check |
| POST | `/auth/register` | no | Create an account (`409` if the email exists) |
| POST | `/auth/login` | no | Get an access token (form-encoded, `username` is the email) |
| GET | `/auth/me` | yes | Current user |
| POST | `/tasks` | yes | Create a task (`201`) |
| GET | `/tasks` | yes | List your tasks (`skip`, `limit` 1-100, `done` filter) |
| GET | `/tasks/{id}` | yes | Get one task (`404` if it does not exist or is not yours) |
| PATCH | `/tasks/{id}` | yes | Partial update |
| DELETE | `/tasks/{id}` | yes | Delete (`204`) |

Full, interactive documentation is available at `/docs` when the app is running.

## Quick start (Docker)

```bash
git clone https://github.com/YOUR_GITHUB_USER/task-manager-api.git
cd task-manager-api
cp .env.example .env        # then edit the values (see Configuration)
docker compose up --build
```

Open <http://localhost:8000/docs>. Database migrations are applied automatically on startup.

Generate a secret key for `SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Using the API

```bash
# 1. Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "demo@example.com", "password": "correct-horse-battery"}'

# 2. Log in (form-encoded, as per the OAuth2 password flow)
curl -X POST http://localhost:8000/auth/login \
  -d "username=demo@example.com&password=correct-horse-battery"

# 3. Call a protected endpoint with the returned token
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Write the README"}'

curl "http://localhost:8000/tasks?done=false&limit=10" \
  -H "Authorization: Bearer <access_token>"
```

In Swagger UI, click **Authorize**, enter the email as `username` and your password, and every request is sent with your token.

## Configuration

All configuration comes from environment variables (see `.env.example`).

| Variable | Description |
|---|---|
| `DATABASE_URL` | SQLAlchemy URL, e.g. `postgresql+psycopg://user:password@host:5432/dbname` |
| `SECRET_KEY` | Secret used to sign JWTs. Use a long random value and never commit it |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime (default `30`) |
| `POSTGRES_PASSWORD`, `POSTGRES_DB` | Used by Docker Compose to create the database container |

## Local development (without Docker)

Requires Python 3.14 and a running PostgreSQL instance.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# set DATABASE_URL and SECRET_KEY in .env, then:
alembic upgrade head
fastapi dev app/main.py
```

## Tests

The tests run against a separate database and refuse to run against one whose name does not end in `_test`.

```bash
# create the test database once
docker compose exec db psql -U postgres -c "CREATE DATABASE tasks_test;"

# point the tests at it (the default assumes the password "dev")
export TEST_DATABASE_URL=postgresql+psycopg://postgres:<password>@localhost:5432/tasks_test
pytest -v
```

On Windows PowerShell use `$env:TEST_DATABASE_URL = "..."`.

The suite covers registration and login, token validation (tampered and expired tokens), task CRUD, pagination and filtering, input validation, and user isolation.

## Database migrations

Schema changes are managed with Alembic.

```bash
alembic revision --autogenerate -m "describe the change"   # review the generated file!
alembic upgrade head
alembic current
alembic downgrade -1
```

## Project structure

```
app/
  main.py          # application entry point
  config.py        # settings from environment variables
  database.py      # engine, session, Base
  models.py        # SQLAlchemy models
  schemas.py       # Pydantic request/response schemas
  security.py      # password hashing and JWT creation
  deps.py          # shared dependencies (current user, db session)
  routers/
    auth.py        # register, login, me
    tasks.py       # task endpoints
alembic/           # migrations
tests/             # pytest suite
Dockerfile
docker-compose.yml
.github/workflows/ci.yml
```

## Design decisions

- **Other users' resources return `404`, not `403`**, so the API never confirms that a resource exists.
- **Login errors are identical** for an unknown email and a wrong password, and a dummy hash is verified for unknown emails to even out response times.
- **Emails are normalised to lower case**, and uniqueness is enforced by the database, so concurrent duplicate registrations are handled safely (`409`).
- **Tokens require `sub` and `exp`**, and the signing algorithm is pinned when verifying.
- **`PATCH` rejects explicit `null`** for fields that cannot be null (`422` instead of a database error).
- **Secrets only come from the environment**, and the container runs as a non-root user.

## Deployment

The app ships as a Docker image that applies migrations on start and listens on `$PORT` (default `8000`). Any container host works. The live demo runs as a Docker web service on Render with a managed PostgreSQL database. Set `DATABASE_URL`, `SECRET_KEY` and `ACCESS_TOKEN_EXPIRE_MINUTES` as environment variables on the host.

## License

Add a license of your choice (for example MIT) before publishing.
