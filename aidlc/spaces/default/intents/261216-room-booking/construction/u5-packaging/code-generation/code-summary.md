# Code Summary — U5 `u5-packaging` (Packaging and CI)

The developer built this from the approved `code-generation-plan.md`, Steps 1–9. The smoke check was written test first. Step 10 is these records.

## Files (all new; no app code changed)

- `backend/Dockerfile`, `backend/.dockerignore`: API image on `python:3.12-slim` with `tzdata`, `.[postgres]`, user `app` (uid 10001), uvicorn on `0.0.0.0:8000 --no-access-log`, scripts in `/app/scripts`
- `frontend/Dockerfile`, `frontend/.dockerignore`, `frontend/nginx.conf`: build on `node:24-slim`, serve with `nginxinc/nginx-unprivileged:1.29-alpine` on 8080; Docker DNS resolver and variable `proxy_pass` so a recreated API is found again; JSON 503 `{"detail": "API not reachable."}` when the API is down; app routes fall back to `index.html`
- `docker-compose.yml`: `db` (`postgres:17.6`, volume `pgdata`, `pg_isready`), `api` (health check on `127.0.0.1:8000/api/health`), `web` (only published port, `${WEB_BIND:-127.0.0.1}:8080`); `:?` guards on user, database, password and `TZ`; `restart: unless-stopped`
- `.github/workflows/ci.yml`: on push; `contents: read`; jobs `verify` (Python 3.12, Node 24, `make setup`, `make verify`), `postgres` (service `postgres:17.6` on 5432, `pg_overlap_check.py`), `images` (both `docker build`s, no push)
- `backend/scripts/smoke_check.py` and `backend/tests/test_smoke_check.py`: httpx only; checks health, rooms, JSON errors, the page, a test room, a past-start booking refused (API clock not behind) and a future booking made (API clock not ahead)
- `docs/deploy.md`: the person's steps for the first deploy, smoke check, time-zone, PostgreSQL check, API-down recovery check, the "API connected" badge by eye, data kept, rollback, backup and restore, changing the password, `WEB_BIND`

## Tests and checks run here

- `make verify` passes: ruff clean; pytest 116 passed (104 earlier units + 12 new); Vitest 35 passed; vite build succeeds.
- Red recorded: before the file existed, "file or directory not found"; then 12 errors, `FileNotFoundError ... scripts/smoke_check.py`.
- Docker 29.9.3 / Compose v5.7.0 were available here:
  - both images built; API runs as `app`; `nginx -t` ok; the web image alone (no API) answered `/api/health` with 503 and served `/my-bookings` (the 503 body itself was not shown by the tool used)
  - `docker compose config` with a throwaway env file: no password → refused with the message; test password → ok, only `web` published on `127.0.0.1:8080`. Throwaway files, containers and images were removed.
- CI YAML read through by eye (PyYAML not installed); CI proves it on the first push.

## Not done here (for the person)

- **`.env.example` (Build and Test loop-back 1, 2026-12-18).** The file tools here are still denied `./.env.*`, so the person created `.env.example` by hand from the content the developer prepared: `POSTGRES_USER=roombooker`, `POSTGRES_DB=roombooker`, `POSTGRES_PASSWORD=` (empty), `TZ=Europe/London`, `WEB_BIND=127.0.0.1`, with comments (copy to `.env`, letters and digits only, set once when the volume is first created, what `0.0.0.0` does). The same rule stops AI-DLC from reading or listing the file, so its contents are the person's to confirm. The Step 6 box for the file is ticked; the `docker compose --env-file .env.example config` check stays open, because it reads the file. `make verify` passes after the fix (233 + 81 tests, build ok).
- The deploy (`docker compose up -d --build`), the smoke check against it, the PostgreSQL check on the laptop, the recovery check, any push and the first CI run.

## Deviations from the plan

1. `.env.example` was created by the person, not by AI-DLC (above).
2. The smoke check normally leaves one booking per run (the past-start one is refused), not two.
3. API health check uses `127.0.0.1`, not `localhost` (IPv6-first resolution inside the container).
4. `**/__pycache__` in `backend/.dockerignore`; standard `proxy_set_header` lines in nginx.
5. One new test assertion is written in an odd but correct form (`== (True, …[1])`); a hook stopped it being reworded.
6. Not added (not in the plan): a `docker compose config` step in CI and a retry on 409 in the smoke check.
