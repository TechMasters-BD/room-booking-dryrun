# Infrastructure Specification — U1 `u1-skeleton`

Sources: `logical-components.md`, `reliability-design.md`, `security-design.md`, `performance-design.md`, `scalability-design.md`, `observability-design.md` (U1 NFR Design), `components.md`, `functional-spec.md` (U1), `contract-summary.md`, team Deployment practice, answers in `infrastructure-design-questions.md` (Q1 = A, Q2 = A).

U1 runs only on the mob laptop. The Docker Compose deploy (PostgreSQL, API, nginx on 8080) is U5's work.

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | two local processes: uvicorn serving `roombooker.api:app` on `localhost:8000` (`make backend`), Vite dev server (`make frontend`) | team practice; no Docker for development (project rule) |
| Networking | browser → Vite dev server → `/api` proxied to `localhost:8000`; nothing listens beyond localhost | same origin, no CORS (S1.7) |
| Storage | SQLite file `backend/roombooker.db` (git-ignored); tests use a temporary file each | NFR5.1; tests stay isolated |
| Environments | development only in U1; the laptop Compose deploy arrives in U5; no staging or production | team Deployment practice |
| IaC approach | none needed in U1; `Makefile`, `backend/pyproject.toml`, `frontend/package.json` + lockfile describe the setup | no cloud account |
| Resource sizing | one API process; database a single small file | a handful of users (SC1.2) |
| Tool install | `make setup`: `python -m venv backend/.venv`, install backend with dev extras (pytest, httpx, ruff) from `pyproject.toml`; `npm ci` in `frontend/`; exact version pins | Q2 = A; repeatable on the laptop |
| Configuration | `DATABASE_URL` from the environment (unset in development) | S1.4, NFR5.1 |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| SQLite | database | stdlib `sqlite3`; file `backend/roombooker.db`; `PRAGMA foreign_keys = ON` per connection; schema steps on start | development and tests |
| PostgreSQL | database | through `psycopg` when `DATABASE_URL` is set; same schema steps | supported by the code in U1, run first in U5 |
| Vite dev proxy | load-balancer / proxy | `/api` → `http://localhost:8000` | development only |

## Shared Infrastructure

| Shared Resource | Owner Unit | Consumer Units | Access Boundary |
|---|---|---|---|
| Database schema (rooms, bookings, schema_version) | U1 (U2 owns the overlap guard) | U2, U3, U4 | only `backend/roombooker/db.py`; changes only as new numbered steps |
| `Makefile` targets | U1 | all units, U5 CI | add targets; never change what `verify` checks without the team |

## Git-ignored

`backend/.venv/`, `*.db`, `frontend/node_modules/`, `frontend/dist/`, `.env`, `.env.*`.
