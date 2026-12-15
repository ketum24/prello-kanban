# Prello

**A full-stack kanban board for small teams.**

Prello lets teams create groups, turn projects into boards, organize work into lists, and move tasks with drag and drop. It includes role-based access, expiring invite links, and a fully async FastAPI backend backed by PostgreSQL.

[Live demo](<your-vercel-url>) · [API docs](<your-render-url>/docs) · [Repository](<your-repo-url>)

## Features

- **Authentication** — register and log in with JWT access tokens.
- **Groups** — keep projects separated and share them with teammates.
- **Roles** — `admin`, `member` and `viewer` permissions enforced on the API.
- **Invite links** — admins generate shareable codes with optional expiry dates and usage limits.
- **Boards, lists and tasks** — the full kanban hierarchy, with task assignment and due dates.
- **Drag and drop** — reorder lists and move tasks between them; changes persist to the API and roll back on failure.
- **Live validation** — username, password and email rules are surfaced while typing.
- **Responsive UI** — a clean, white Tailwind interface that works on mobile and desktop.

## Tech stack

| Layer | Tools |
| --- | --- |
| Backend | FastAPI, SQLAlchemy 2.0 (async), Pydantic v2, PyJWT, pwdlib (Argon2), Uvicorn |
| Frontend | React 19, React Router 7, Vite, Tailwind CSS 4, dnd-kit |
| Database | PostgreSQL (Supabase) in production, SQLite for local development and tests |
| Migrations | Alembic |
| Infrastructure | Render (API), Vercel (web), Supabase (database) |

## Architecture

The backend is split into thin HTTP routes, reusable auth/role dependencies, async CRUD helpers, ORM models, and Pydantic schemas that validate data at the edges.

- `app/api/routes/` — endpoints grouped by resource
- `app/api/deps.py` — `get_current_user` and `require_editor` dependencies
- `app/crud.py` — async database helpers with eager loading
- `app/models.py` — SQLAlchemy models
- `app/schemas/` — request and response models
- `frontend/src/pages/` — route-level screens
- `frontend/src/components/` — design system, forms and kanban components
- `frontend/src/lib/validation.js` — shared client-side validation rules

## Project structure

```text
prello-kanban-app/
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── routes/
│   ├── core/
│   │   ├── db.py
│   │   └── security.py
│   ├── schemas/
│   ├── crud.py
│   ├── main.py
│   └── models.py
├── frontend/
│   └── src/
│       ├── components/
│       ├── lib/
│       └── pages/
├── migrations/
│   └── versions/
├── tests/
├── alembic.ini
├── Procfile
├── requirements.txt
└── pyproject.toml
```

## Getting started

**Prerequisites:** Python 3.13+, Node.js 20+, npm.

### 1. Backend

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`, with interactive docs at `/docs` and the OpenAPI schema at `/openapi.json`.

### 2. Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000/api
```

Then start the dev server:

```bash
npm run dev
```

The app runs at `http://localhost:5173`. Production build and lint:

```bash
npm run build
npm run lint
```

## Environment variables

### Backend (`.env`)

| Variable | Purpose | Example |
| --- | --- | --- |
| `DATABASE_URL` | Async SQLAlchemy connection string | `sqlite+aiosqlite:///./PrelloKanban.db` |
| `SECRET_KEY` | JWT signing key | `change-me` |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `DEBUG` | Debug mode flag | `TRUE` |
| `PRELLO_PUBLIC_API_URL` | Public API base URL | `http://localhost:8000` |
| `PRELLO_PUBLIC_WEB_URL` | Public web URL, used to build invite links | `http://localhost:5173` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173` |

### Frontend

| Variable | Purpose |
| --- | --- |
| `VITE_API_URL` | API base URL, including `/api` (baked in at build time) |

`app/core/db.py` normalizes `postgres://` and `postgresql://` URLs to `postgresql+asyncpg://`. Supabase's session pooler should use port `5432` and append `?ssl=require` to the connection string.

## Database migrations with Alembic

Alembic owns schema changes. Migrations live in `migrations/versions/`, configuration is in `alembic.ini`, and `migrations/env.py` loads the root `.env` and runs against the async engine.

Apply all pending migrations:

```bash
alembic upgrade head
```

Create a new migration after changing models:

```bash
alembic revision --autogenerate -m "add due date to tasks"
```

Inspect the current state:

```bash
alembic current
alembic history --verbose
```

Roll back one migration:

```bash
alembic downgrade -1
```

A few things worth knowing:

- Autogenerate compares the database against `Base.metadata` from `app.models`, so make sure new models are imported there.
- Always review generated migrations before committing — column types, defaults and `ondelete` behavior may need manual edits.
- The production start command (`Procfile`) runs `alembic upgrade head` before Uvicorn starts, so every deploy applies pending migrations automatically.
- On startup, `init_models()` also creates missing tables for a fresh local SQLite database; Alembic remains the source of truth for schema changes.

## API overview

All endpoints are under `/api`. Authenticated requests use `Authorization: Bearer <token>`.

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/users/register` | Create an account |
| `POST` | `/api/auth/login` | Log in and receive a JWT |
| `GET` | `/api/users/me` | Current user |
| `GET` | `/api/groups` | Groups the current user belongs to |
| `POST` | `/api/groups` | Create a group |
| `GET` | `/api/groups/{group_id}` | Group details |
| `DELETE` | `/api/groups/{group_id}` | Delete a group and everything in it (admin) |
| `POST` | `/api/groups/{group_id}/invites` | Generate an invite link |
| `POST` | `/api/invite/{code}` | Accept an invite and join a group |
| `GET` | `/api/groups/{group_id}/boards` | Boards in a group |
| `POST` | `/api/groups/{group_id}/boards` | Create a board |
| `GET` | `/api/groups/{group_id}/boards/{board_id}` | Board with lists and tasks |
| `GET` | `/api/boards/{board_id}/lists` | Lists in a board |
| `POST` | `/api/boards/{board_id}/lists` | Create a list |
| `DELETE` | `/api/boards/{board_id}/lists/{list_id}` | Delete a list and its tasks (admin) |
| `POST` | `/api/boards/{board_id}/lists/reorder` | Reorder lists |
| `GET` | `/api/lists/{list_id}/tasks` | Tasks in a list |
| `POST` | `/api/lists/{list_id}/tasks` | Create a task |
| `GET` | `/api/lists/{list_id}/tasks/{task_id}` | Task details |
| `PATCH` | `/api/lists/{list_id}/tasks/{task_id}` | Update a task |
| `DELETE` | `/api/lists/{list_id}/tasks/{task_id}` | Delete a task |
| `POST` | `/api/{group_id}/tasks/reorder` | Reorder or move tasks |
| `GET` | `/api/groups/{group_id}/members/me` | Current user's role in a group |
| `GET` | `/api/groups/{group_id}/members/{user_id}/tasks` | Tasks assigned to a member |

## Roles and permissions

| Role | Permissions |
| --- | --- |
| `admin` | Manage the group, boards and invite links; edit lists and tasks |
| `member` | View the group and boards; edit lists and tasks |
| `viewer` | Read-only access |

## Testing

The backend test suite uses an in-memory SQLite database, `httpx.AsyncClient` and `ASGITransport`:

```bash
pytest
```

## Deployment

### API — Render

- **Root directory:** repository root
- **Build command:** `pip install -r requirements.txt`
- **Start command:** from `Procfile` — `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health check path:** `/docs`
- **Environment:** `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`, `CORS_ALLOWED_ORIGINS`, `PRELLO_PUBLIC_API_URL`, `PRELLO_PUBLIC_WEB_URL`

### Frontend — Vercel

- **Root directory:** `frontend`
- **Framework:** Vite
- **Build command:** `npm run build`
- **Output directory:** `dist`
- **Environment:** `VITE_API_URL=https://<render-service>.onrender.com/api`

`VITE_API_URL` is baked in at build time, so setting it for Production and Preview and redeploying without cache is required whenever it changes.

### Database — Supabase

Use the session pooler connection string (port `5432`) and append `?ssl=require`. No code changes are needed: the app rewrites the scheme to `postgresql+asyncpg://` automatically.

> Free-tier note: Render services sleep after inactivity and free Supabase projects pause when idle, so the first request after a quiet period can take 30–60 seconds.

## Roadmap

