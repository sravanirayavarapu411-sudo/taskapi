# Task Manager API: Design Document

## 1. Overview
A REST API where users register, log in, and manage their own tasks.
Each user can only see and modify their own tasks.

## 2. Tech stack
Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PostgreSQL 16 (Docker),
PyJWT, bcrypt, pytest, ruff, Docker Compose, Render.

## 3. Out of scope
Refresh tokens, roles/admin, password reset, email verification,
Alembic migrations, rate limiting, frontend.

## 4. Database schema

### users
| Column | Type | Constraints |
|---|---|---|
| id | int | PK, auto-increment |
| email | varchar(255) | unique, not null |
| password_hash | varchar(255) | not null |

### tasks
| Column | Type | Constraints |
|---|---|---|
| id | int | PK, auto-increment |
| title | varchar(200) | not null |
| description | text | nullable |
| status | enum (todo, in_progress, done) | default todo |
| due_date | date | nullable |
| owner_id | int | FK to users.id, not null, ON DELETE CASCADE |
| created_at | timestamptz | default now |

Relationship: one user has many tasks.

## 5. ER diagram

```mermaid
erDiagram
    USERS ||--o{ TASKS : owns
    USERS {
        int id PK
        string email UK
        string password_hash
    }
    TASKS {
        int id PK
        string title
        text description
        string status
        date due_date
        int owner_id FK
        timestamptz created_at
    }
```​
```
Note: in your file, the closing line is just three backticks. I added an invisible character above only so this message displays correctly. Type the closing fence normally.

How to read `||--o{`: "exactly one user" on the left, "zero or many tasks" on the right.

**Step 6: Endpoint table.**
```markdown
## 6. Endpoints
| Method | Path | Auth | Purpose | Success | Errors |
|---|---|---|---|---|---|
| GET | /health | No | Liveness check | 200 | none |
| POST | /auth/register | No | Create user | 201 | 409 email exists, 422 |
| POST | /auth/login | No | Return JWT access token | 200 | 401 wrong credentials |
| POST | /tasks | Yes | Create task (owner = current user) | 201 | 401, 422 |
| GET | /tasks | Yes | List my tasks (?status=&page=&page_size=) | 200 | 401 |
| GET | /tasks/{id} | Yes | Get one of my tasks | 200 | 401, 404 |
| PUT | /tasks/{id} | Yes | Update my task | 200 | 401, 404, 422 |
| DELETE | /tasks/{id} | Yes | Delete my task | 204 | 401, 404 |
```
These exact paths and status codes are the contract for the whole project.

**Step 7: Design decisions, with the reason for each.**
```markdown
## 7. Design decisions
- **Password hashing:** only bcrypt hashes are stored. Responses never include password_hash.
  Reason: if the database leaks, real passwords are not exposed.
- **Login:** OAuth2 password form (username field = email), so Swagger's Authorize button works.
- **Token:** JWT (HS256), subject = user id, expires in 60 minutes, secret from .env.
  Sent as `Authorization: Bearer <token>`.
- **Route protection:** one reusable dependency, `get_current_user`.
- **Ownership:** every task query filters by `owner_id = current user`.
  Another user's task returns 404 (not 403), so nobody can probe which IDs exist.
- **Status:** an enum. Invalid values give 422.
- **Pagination:** page default 1, page_size default 10, maximum 100.
- **Secrets:** live in .env (never committed). .env.example is committed.
```
Think of "404 instead of 403" as a hotel desk that says "no such guest" instead of "that guest is here, but I can't tell you."

## 4. Checkpoint
1. In VS Code, open `design.md` and press `Ctrl+Shift+V` to see the preview. The tables should render as tables.
2. The Mermaid diagram will probably show as plain code in the VS Code preview. That is fine. For a quick look, install the extension **Markdown Preview Mermaid Support**, or just check it on GitHub tomorrow, which renders Mermaid automatically.
3. Done when: all 7 sections are in the file and match this brief (same names, `owner_id`, status codes).

## 5. Check questions (answer when you reply)
1. Why does `tasks` have an `owner_id` foreign key, and what does `ON DELETE CASCADE` do?
2. Why do we return 404 instead of 403 when user A asks for user B's task?
3. Why do we store `password_hash` and not the password itself?

## 6. Wrap-up
- **Commit message (we will use it tomorrow, because git does not exist yet):** `docs: add initial design document`
- **First thing tomorrow:** open Docker Desktop and create an empty GitHub repo named `taskapi` (no README, no .gitignore).

Reply with your three answers, or paste any problem you hit.