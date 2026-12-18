# CI/CD Pipeline — U5 `u5-packaging`

Sources: `security-design.md` (D11, D13), `infrastructure-specification.md` and `monitoring-design.md` in this folder, `contract-summary.md` (C1), `components.md`, team Deployment and Way of Working practices (`team.md`: CI runs `make verify` and builds both images on every push; deploy by hand after CI is green; a person pushes, never the AI), answers in `nfr-requirements-questions.md` (Q2 = A: PostgreSQL check in CI).

## `.github/workflows/ci.yml`

- **Trigger:** `on: push` (all branches) and `workflow_dispatch`.
- **Permissions:** `contents: read`. No repository secrets are used.
- **Actions** pinned to major versions: `actions/checkout@v5`, `actions/setup-python@v6`, `actions/setup-node@v5`.

| Job | Steps | Proves |
|---|---|---|
| `verify` | Python 3.12, Node 24 (npm cache on `frontend/package-lock.json`), `make setup`, `make verify` | ruff, all backend and frontend tests, the frontend build (NFR4.3) |
| `postgres` | service `postgres:17.6` with `POSTGRES_PASSWORD: ci-only-password` (a fixed test value for this throwaway database, never used for the deploy), health option `pg_isready`; Python 3.12; `pip install './backend[postgres]'`; `DATABASE_URL=postgresql://postgres:ci-only-password@localhost:5432/postgres python backend/scripts/pg_overlap_check.py` | the database guard and the 20-round concurrency check on real PostgreSQL (NFR1.8) |
| `images` | `docker build backend` and `docker build frontend`, tagged `roombooker-api:ci` and `roombooker-web:ci`, not pushed anywhere | both images build (NFR4.3) |

The three jobs run in parallel; CI is green only when all three pass.

## Deploy (by a person, not CI)

`docs/deploy.md` gives the steps, written for the person on the mob laptop:
1. `git pull` on `main` after CI is green.
2. First time only: `cp .env.example .env` and fill in `POSTGRES_PASSWORD` (letters and digits) and `TZ`.
3. `docker compose up -d --build`.
4. `docker compose ps` until `api` is healthy.
5. `backend/.venv/bin/python backend/scripts/smoke_check.py` (all PASS); `docker compose exec api date`; `docker compose exec api python scripts/pg_overlap_check.py` (PASS).
6. Rollback: `git checkout <previous main commit>` then `docker compose up -d --build`; the volume is kept and older builds run on a newer schema with a warning.
7. Backup when wanted: `docker compose exec db pg_dump -U roombooker roombooker > backup.sql`.

Local development stays `make backend` / `make frontend`; Docker is not needed for it (project rule).
