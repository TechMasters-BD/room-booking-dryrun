# Infrastructure Specification — U5 `u5-packaging`

Sources: `security-design.md` (this unit's NFR Design, decisions D1–D13, and its review: 2 Major, 5 Minor), `components.md` (the API with its database module, the web app), `contract-summary.md` (C1: nginx serves the frontend and forwards `/api`; the API is not public), `docs/technical-environment.md` (Python 3.12 or later, Node.js 24, Docker Compose on the mob laptop), team Deployment practice (`team.md`). No cloud account: everything runs on one laptop and in GitHub Actions. As a packaging unit, U5 has no `performance-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md` or `functional-spec.md` of its own; `security-design.md` holds all its design decisions, including reliability (health checks, restarts, kept data) and observability (smoke check).

## Files U5 adds

| File | Purpose |
|---|---|
| `backend/Dockerfile` | API image |
| `frontend/Dockerfile` | web image (build, then nginx) |
| `frontend/nginx.conf` | static files, `/api/` proxy, JSON 503 fallback |
| `docker-compose.yml` | `db`, `api`, `web` |
| `.env.example` | variable names, no secret values |
| `.dockerignore` files (backend, frontend) | keep `.venv`, `node_modules`, `dist`, `*.db`, `.env` out of images |
| `.github/workflows/ci.yml` | CI (see `cicd-pipeline.md`) |
| `backend/scripts/smoke_check.py` (+ `backend/tests/test_smoke_check.py`) | deploy smoke check, written test first against a fake transport |
| `docs/deploy.md` | the person's deploy, smoke, backup and rollback steps |

## Images

- **Versions:** `python:3.12-slim` and `node:24-slim`, the versions `docs/technical-environment.md` names, so the deploy and CI prove the documented floor (the laptop's venv runs 3.14 and keeps doing so); `nginxinc/nginx-unprivileged:1.29-alpine`; `postgres:17.6`. (NFR Design review, Minor 4.)
- **API:** installs `tzdata`; `pip install --no-cache-dir '.[postgres]'` from `backend/`; user `app`; `CMD ["uvicorn", "roombooker.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]`, matching the Makefile's access-log choice. (Minor 1.)
- **Web:** stage 1 `npm ci` and `npx vite build`; stage 2 copies `dist/` and `nginx.conf`; listens on 8080 as user `nginx`.

## nginx

- `resolver 127.0.0.11 valid=10s;` (Docker's DNS) and `set $api http://api:8000;` then `proxy_pass $api;` in `location /api/`, so a recreated `api` container with a new address is found again within 10 s; no `web` restart is needed. (Review Major 1.)
- `proxy_intercept_errors off;` plus `error_page 502 503 504 = @api_down;`. The `@api_down` location sets `default_type application/json;` and does `return 503 '{"detail": "API not reachable."}';`. (Minor 6.)
- `location /` uses `try_files $uri /index.html;` for the app's routes (`/book`, `/my-bookings`).

## Compose

- **`db`:** `postgres:17.6`, env from `.env`, volume `pgdata`, health check `pg_isready -U $POSTGRES_USER -d $POSTGRES_DB` (interval 5 s, timeout 3 s, retries 10), no ports.
- **`api`:** built from `backend/`, `DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}@db:5432/${POSTGRES_DB}`, `TZ=${TZ:?set TZ in .env}`, `depends_on: db: condition: service_healthy`. Health check via Python's `urllib` on `/api/health` (interval 10 s, timeout 3 s, retries 5, start period 10 s). No ports. (Minor 1.)
- **`web`:** built from `frontend/`, `ports: ["${WEB_BIND:-127.0.0.1}:8080:8080"]`, `depends_on: api: condition: service_healthy`. By default only the laptop itself can open the app; the team sets `WEB_BIND=0.0.0.0` in `.env` only if they want others on the network to use it, knowing there is no sign-in. (Minor 3.)
- `restart: unless-stopped` on all three.

## Configuration rules

- `.env.example` lists `POSTGRES_USER=roombooker`, `POSTGRES_DB=roombooker`, `POSTGRES_PASSWORD=` (empty), `TZ=Europe/London`, `WEB_BIND=127.0.0.1`, with a comment: letters and digits only, and the password is set when the volume is first created; changing it later needs `ALTER USER` inside the database or a fresh volume (`docs/deploy.md`). (Minor 2.)
- The DB user is the image's superuser so schema step 2 can create `btree_gist` (trade-off recorded in D6).

## Time zone check (NFR3.4)

There is no endpoint that returns the API's time, so the check uses the container and the booking rule itself (Review Major 2):
1. `docker compose exec api date` must show the same local time as the laptop's `date`.
2. `smoke_check.py` posts a booking whose start is the current quarter hour minus 15 minutes, by the laptop's clock, for a room it creates, and expects 422 "A booking cannot start in the past."; then a booking two days ahead and expects 201. The room's name starts with `smoke-` plus the time, so it is easy to spot. Rooms cannot be deleted in this app; the one test room per smoke run is accepted.

## Hand-off from U2

- `pg_overlap_check.py` runs in CI against `postgres:17.6` and by hand after each deploy (`docs/deploy.md`): `docker compose exec api python scripts/pg_overlap_check.py` (the script is copied into the image under `/app/scripts`).
