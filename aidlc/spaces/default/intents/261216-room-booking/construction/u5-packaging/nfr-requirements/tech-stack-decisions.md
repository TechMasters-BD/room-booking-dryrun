# Tech Stack Decisions — U5 `u5-packaging`

Sources: `docs/technical-environment.md` (deploy: Docker Compose on the mob laptop; CI: GitHub Actions), `unit-of-work.md` (U5), `contract-summary.md` (C1: nginx serves the frontend and forwards `/api`), `security-requirements.md` in this folder, U1 and U2 pins (Python 3.14 tested, Node 26, `psycopg[binary]` 3.3.10 in the `postgres` extra), answers in `nfr-requirements-questions.md` (Q1 = A, Q2 = A).

| Decision | Choice | Why |
|---|---|---|
| API image | `python:3.14-slim` (pinned minor tag), `pip install './backend[postgres]'`, uvicorn on 8000, non-root user | matches the Python the suite runs on; the `postgres` extra brings psycopg |
| Frontend image | two stages: `node:26-slim` runs `npm ci` and `vite build`; `nginxinc/nginx-unprivileged` (pinned tag) serves `dist/` on 8080 and proxies `/api/` to `api:8000` | one published port; nginx runs without root |
| Database | `postgres:17` (pinned major) with a named volume; `POSTGRES_USER`, `POSTGRES_DB`, `POSTGRES_PASSWORD` from `.env` | official image; the superuser can create `btree_gist` |
| Configuration | `.env` (git-ignored) and `.env.example` (committed, names only); Compose builds `DATABASE_URL` for the API from those values; `TZ` from `.env` too | no secrets in files (S5.1) |
| Start order | the API waits for PostgreSQL's health check (`pg_isready`) before starting | the API fails fast if the database is missing at start (U1 NFR5.4) |
| CI | one GitHub Actions workflow on every push: job 1 `make setup` + `make verify` on `ubuntu-latest` with Python 3.14 and Node 26; job 2 a `postgres:17` service and `pg_overlap_check.py`; job 3 `docker build` of both images (no push to any registry) | team practice; Q2 = A |
| Smoke check | `backend/scripts/smoke_check.py`, run by the person after a deploy: Python and `httpx` (no curl) against `http://localhost:8080/api/health` and prints PASS or FAIL | httpx is the only HTTP client (project rule) |
| No new app libraries | none | U5 is packaging only |
