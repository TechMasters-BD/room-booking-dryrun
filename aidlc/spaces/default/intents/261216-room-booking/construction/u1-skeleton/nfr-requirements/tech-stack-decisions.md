# Tech Stack Decisions — U1 `u1-skeleton`

Sources: `docs/technical-environment.md` via `requirements.md` (Constraints), team and project rules, `contract-summary.md`, answers in `functional-design-questions.md` and `nfr-requirements-questions.md`.

The stack was fixed before this stage; this file records it for U1 with the reason for each choice.

| Area | Choice | Why |
|---|---|---|
| Backend language | Python 3.12+ | technical environment |
| Web framework | FastAPI, served by uvicorn | technical environment; JSON API with request validation |
| Database access | standard-library `sqlite3`; `psycopg` (v3) only when `DATABASE_URL` is a PostgreSQL URL; plain SQL in `backend/roombooker/db.py` | no ORM for the booking rule (project rule); one module talks to the database (team layout) |
| Time columns | timestamp without zone on PostgreSQL, ISO text on SQLite | FD Q1 = A |
| Name uniqueness | unique index on lower(trimmed name) on both databases | FD Q2 = A; database enforces it |
| HTTP client in tests | `httpx` (FastAPI test client) | project rule: `httpx` only, never `requests` |
| Backend tests and lint | pytest; `ruff check` from `backend/pyproject.toml`; no formatter | team practice |
| Frontend | React 18 + Vite, plain JavaScript (`.jsx`), Node 24 | technical environment; no TypeScript (project rule) |
| Styles | plain CSS in `frontend/src/styles.css` | project rule: no CSS framework |
| Frontend tests | Vitest + Testing Library + jsdom | team practice |
| Dev proxy | Vite proxies `/api` to `http://localhost:8000` | same origin, no CORS (S1.7) |
| Build and check | `Makefile`: setup, backend, frontend, test, verify | team practice |
| Text | plain English strings in code | team choice (not multilingual) |

Alternatives rejected: an ORM (forbidden for the booking rule, and two access styles would split `db.py`); Docker for development (forbidden); TypeScript (forbidden).
