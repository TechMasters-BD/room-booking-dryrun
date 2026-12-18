# Build Instructions — Room Booker

Sources: the five units' `code-generation/code-summary.md` and `unit-test-instructions.md` (U1 skeleton, U2 book a room, U3 my bookings, U4 availability, U5 packaging); `Makefile`; `docker-compose.yml`; `docs/deploy.md`; team practices in `team.md` (Testing Posture, Deployment, Code Style).

## Prerequisites

| Tool | Version | Used for |
|---|---|---|
| Python | 3.12 (CI and the API image); 3.12 or newer locally | backend |
| Node.js and npm | 24 (CI and the web image) | frontend |
| make | any | the team's commands |
| Docker with Compose | any recent | the deploy on the mob laptop and CI images only; never for local development (project rule) |

No database server is needed to build or test: development and tests use SQLite. PostgreSQL is used only by the Compose deploy and by CI's `postgres` job.

## Install dependencies

From the repository root:

```bash
make setup
```

This creates `backend/.venv`, installs the backend with its dev tools (`pip install -e './backend[dev]'`, exact pins from `backend/pyproject.toml`), and installs the frontend from the lockfile (`npm ci`). `make setup` does not install the `postgres` extra (psycopg); only the API image and CI's `postgres` job need it.

## Environment

| Variable | Where | Meaning |
|---|---|---|
| `DATABASE_URL` | optional | Unset: SQLite file `backend/roombooker.db` (git-ignored). A `postgresql://` URL: PostgreSQL (deploy only). Anything else stops the API at start. |
| `ROOMBOOKER_DB_PATH` | optional | Another SQLite file path when `DATABASE_URL` is unset. |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `TZ`, `WEB_BIND` | `.env` beside `docker-compose.yml`, deploy only | Compose refuses to start when any required one is missing. `.env` is git-ignored and never committed. |

## Build and check

```bash
make verify
```

`make verify` runs four checks in order and stops at the first failure:

1. `ruff check .` in `backend/`
2. the backend tests (`pytest`)
3. the frontend tests (`vitest run`)
4. the frontend build (`vite build`, output in `frontend/dist/`, git-ignored)

The command exits 0 only when all four pass. This is the team's one check before any work lands on `main`.

Run the app locally in two terminals: `make backend` (API on port 8000) and `make frontend` (Vite on port 5173, forwarding `/api` to 8000).

## Deploy images (not run in this stage)

A person builds and starts the images on the mob laptop with Docker Compose, following `docs/deploy.md`. CI builds both images on every push. This stage never deploys, and never builds or starts the images.

## Troubleshooting

| Problem | Fix |
|---|---|
| `make setup` uses an older Python | Install Python 3.12; the Makefile prefers `python3.12` when it is on the path. |
| `Database start failed: DatabaseConfigError` at API start | `DATABASE_URL` is set to something other than a `postgresql://` URL. Unset it for SQLite. |
| `Database start failed: OperationalError: unable to open database file` | The SQLite path's folder does not exist or cannot be written. |
| `ModuleNotFoundError: psycopg` with a PostgreSQL URL | The `postgres` extra is not installed locally. That is expected: PostgreSQL is for the deploy and CI. |
| pytest warns `StarletteDeprecationWarning ... httpx2` | Known warning from the pinned FastAPI test client. It is harmless and is not a failure. |
| Compose says `set POSTGRES_PASSWORD in .env` | Create `.env` from `.env.example` and fill in the password. |
