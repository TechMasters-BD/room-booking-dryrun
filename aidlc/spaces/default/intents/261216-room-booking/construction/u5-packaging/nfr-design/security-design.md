# Security Design — U5 `u5-packaging`

Sources: `security-requirements.md` and `tech-stack-decisions.md` (this unit's NFR Requirements: NFR1.8, NFR2.4, NFR3.4, NFR4.3, NFR5.8, S5.1–S5.7), `contract-summary.md` (C1: nginx serves the frontend and forwards `/api`; the API is not public), the NFR Requirements review (six Minor notes, all answered below), project rules (`project.md`: httpx only, no Docker for local development). As a packaging unit, U5 has no `performance-requirements.md`, `scalability-requirements.md`, `reliability-requirements.md`, `observability-requirements.md` or `functional-spec.md` of its own; its reliability, observability and performance points (health checks, restart policy, kept data, smoke check) are covered by the IDs in `security-requirements.md` and are designed here.

## Shape of the deploy

```text
 laptop :8080 ──► nginx (frontend image, unprivileged)
                    ├─ /          → built files in /usr/share/nginx/html (SPA fallback to index.html)
                    └─ /api/      → http://api:8000/api/
                 api (uvicorn, non-root, TZ from .env)
                    └─ DATABASE_URL → db:5432
                 db (postgres:17, named volume pgdata)
 Only nginx publishes a port. api and db sit on the default Compose network.
```

## Decisions

| ID | Design | Meets |
|---|---|---|
| D1 | **Secrets:** `.env` (git-ignored, already in `.gitignore`) holds `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `TZ`. `.env.example` is committed with names and empty or example non-secret values. Compose uses `${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}` so it refuses to start without it. | S5.1 |
| D2 | **`DATABASE_URL` without URL-encoding trouble:** the API reads only `DATABASE_URL` (U1 code is unchanged), which Compose builds from the `.env` parts as `postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}`, and `.env.example` says to use a password of letters and digits only, which keeps that URL valid without encoding. (Review note 1.) | S5.1 |
| D3 | **One published port:** only `web` has `ports: ["8080:8080"]`; `api` and `db` have none. | S5.2 |
| D4 | **Non-root:** the API image creates user `app` and runs `USER app`; the web image is `nginxinc/nginx-unprivileged` (listens on 8080 as user `nginx`). | S5.3 |
| D5 | **Pinned bases:** tags pinned to a minor version (`python:3.14-slim`, `node:26-slim`, `nginxinc/nginx-unprivileged:1.29-alpine`, `postgres:17.6`); exact digests are not used for this workshop app, a deliberate trade-off (rebuilds pick up security patches within the minor). Python packages come from the exact pins in `backend/pyproject.toml` with the `postgres` extra; the frontend uses `npm ci` against `package-lock.json`. (Review note 6.) | S5.4 |
| D6 | **`btree_gist` rights:** the API connects as the Compose `POSTGRES_USER`, which the official image makes a superuser, so schema step 2 can create the extension. Recorded trade-off: least privilege is given up for a one-laptop deploy with no outside port on the database; a separate app user is the fix if the database is ever shared. (Review note 4.) | S5.5 |
| D7 | **API errors stay JSON through nginx:** nginx passes API answers unchanged (`proxy_intercept_errors off`). When the API is down, nginx's own 502/504 is replaced by `error_page 502 503 504 = @api_down`, which answers `{"detail": "API not reachable."}` with status 503 and `Content-Type: application/json`. (Review note 2.) | NFR2.4 |
| D8 | **API health and restart:** the `api` service has a health check that calls `/api/health` with Python's standard library (`python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"`; no extra client in the image), and `restart: unless-stopped` on all three services. `web` starts after `api` is healthy; `api` starts after `db` is healthy (`pg_isready`). (Review note 2.) | NFR2.4, NFR5.8 |
| D9 | **Time zone:** `TZ` comes from `.env` (example `Europe/London`); the API image installs `tzdata` (`apt-get install -y --no-install-recommends tzdata`) so `TZ` resolves. The smoke check prints the API's `now` beside the laptop's. (Review note 3.) | NFR3.4 |
| D10 | **Data kept:** named volume `pgdata` mounted at `/var/lib/postgresql/data`. Backup is by hand: `docker compose exec db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > backup.sql`, written in the deploy notes; no automatic backup for this workshop app. (Review note 6.) | NFR5.8 |
| D11 | **CI:** one workflow `.github/workflows/ci.yml`, on every push, `permissions: contents: read`, no repository secrets. Job `verify`: Python 3.14 and Node 26, `make setup`, `make verify`. Job `postgres`: service `postgres:17.6` with a fixed test password set in the job only, installs `./backend[postgres]`, runs `backend/scripts/pg_overlap_check.py` with that job's `DATABASE_URL`. Job `images`: `docker build` of both images, no push. The PostgreSQL job is in U5 because the person chose it (Q2 = A), adding to `unit-of-work.md`. (Review note 5.) | NFR1.8, NFR4.3, S5.6 |
| D12 | **Smoke check:** `backend/scripts/smoke_check.py`, run by the person with the backend's own venv (`backend/.venv/bin/python backend/scripts/smoke_check.py`, where `httpx` is already installed), checks through `http://localhost:8080`: `GET /api/health` is `{"status": "ok"}`; `GET /api/rooms` is JSON; an unknown path under `/api` answers JSON with `detail`; `GET /` is the app page. It prints PASS or FAIL per check and exits non-zero on a failure. (Review note 5.) | NFR2.4, smoke check |
| D13 | **No Docker for development:** Makefile targets stay as they are; Docker files are used only by `docker compose` on the mob laptop and by CI. | S5.7 |

## Rollback

Redeploy the previous `main` commit with `docker compose up -d --build`. U2 made older builds run on a newer schema with a warning, and the volume is kept, so no data step is needed.
