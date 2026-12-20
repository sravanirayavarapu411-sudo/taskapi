# Task Manager API

A REST API where users register, log in, and manage their own tasks.
Each user can only see and change their own tasks.

## Tech stack
Python, FastAPI, SQLAlchemy 2.0, Pydantic v2, PostgreSQL 16, JWT (PyJWT),
bcrypt, pytest, ruff, Docker Compose.

## Architecture

```mermaid
flowchart LR
    Client["Client / Swagger UI"] -->|"HTTP + JWT"| API["FastAPI app"]
    API -->|"SQLAlchemy"| DB[("PostgreSQL 16")]
```

## Endpoints

| Method | Path | Auth | Purpose | Success | Errors |
|---|---|---|---|---|---|
| GET | /health | No | Liveness check | 200 | none |
| POST | /auth/register | No | Create user | 201 | 409, 422 |
| POST | /auth/login | No | Return JWT access token | 200 | 401 |
| POST | /tasks | Yes | Create task | 201 | 401, 422 |
| GET | /tasks | Yes | List my tasks (`?status=&page=&page_size=`) | 200 | 401 |
| GET | /tasks/{id} | Yes | Get one of my tasks | 200 | 401, 404 |
| PUT | /tasks/{id} | Yes | Update my task | 200 | 401, 404, 422 |
| DELETE | /tasks/{id} | Yes | Delete my task | 204 | 401, 404 |

## Run it locally with Docker

```bash
git clone https://github.com/sravanirayavarapu411-sudo/taskapi.git
cd taskapi
cp .env.example .env
# edit .env and set SECRET_KEY:
#   python -c "import secrets; print(secrets.token_hex(32))"
docker compose up --build
```
Open http://localhost:8000/docs for the interactive API documentation.

## Run the tests

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d db
docker compose exec db psql -U taskuser -d taskdb -c "CREATE DATABASE taskdb_test;"
pytest
```

## Try it with curl

```bash
BASE=http://localhost:8000

curl -X POST $BASE/auth/register -H "Content-Type: application/json" \
  -d '{"email":"a@example.com","password":"password123"}'

curl -X POST $BASE/auth/login -d "username=a@example.com&password=password123"
# copy the access_token from the response
TOKEN=PASTE_TOKEN_HERE

curl -X POST $BASE/tasks -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"title":"Learn FastAPI"}'

curl "$BASE/tasks?status=todo&page=1&page_size=10" -H "Authorization: Bearer $TOKEN"
```

## Design decisions
- Passwords are stored only as bcrypt hashes and never returned.
- JWT (HS256), 60-minute expiry, secret loaded from environment variables.
- Every task query filters by `owner_id`. Another user's task returns 404,
  so task IDs cannot be probed.
- Status is an enum, and pagination is capped at 100 per page.

See [docs/design.md](docs/design.md) for the full design.  