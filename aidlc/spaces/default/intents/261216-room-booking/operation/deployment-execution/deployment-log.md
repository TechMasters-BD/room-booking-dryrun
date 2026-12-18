# Deployment Log — Room Booker

## Attempt 1: `deploy-20261218-1159`. FAILED, rolled back

- **Commit:** `7727413` on `main`, the same as `origin/main`. CI run 50343946563 succeeded at 2026-12-18T16:58:07Z.
- **Run by:** AI-DLC in the chat, at the person's request (Q1 = B). Every command was shown before it ran. `.env` was created by the person and never opened by AI-DLC.
- **Laptop clock:** 2026-12-18 12:00 EST (17:00 UTC).

| # | Step | Command | Result |
|---|---|---|---|
| 0 | Up to date | `git fetch` then `git status -sb` | `main...origin/main`, nothing to pull |
| 0 | First deploy? | `docker compose ps -a`; `docker volume ls --filter name=pgdata` | no Room Booker containers and no `room-booking-dryrun_pgdata` volume. First deploy, so no backup |
| 1 | Name | `date +deploy-%Y%m%d-%H%M` | `deploy-20261218-1159` |
| 2 | Build and start | `docker compose up -d --build` | images built; volume `room-booking-dryrun_pgdata` created; db, api and web started |
| 3 | Health | `docker compose ps` | db healthy, api healthy, web up on `127.0.0.1:8080` (see `health-check-report.md`) |
| 4 | Smoke check | `backend/.venv/bin/python backend/scripts/smoke_check.py` | **FAIL** on "future start booked", exit 1 (see `smoke-test-results.md`) |
| — | Clocks (evidence) | `docker compose exec -T api date`; `date`; `date -u` | api `23:00:41 +06`, laptop `12:00:41 EST`, UTC `17:00:41`. Same moment, different time zones |
| — | Rollback | `docker compose down` | containers and network removed; volume `room-booking-dryrun_pgdata` kept |

Steps 5–8 (time zone, database guard, "API connected", tags) did not run. Nothing was tagged, and `deployed` does not exist yet.

### Cause

The `TZ` value in `.env` gives a UTC+6 zone, but the laptop runs on EST (UTC−5). The API reads "now" in its own `TZ`, so it judged 12:15 EST to be in the past. The code, the images and CI are fine. This is the deploy setting NFR3.4 guards ("API container uses the laptop's `TZ`"), and the smoke check caught it as designed.

### What is left behind

- The volume `room-booking-dryrun_pgdata` holds the new schema and the test room `smoke-20261218-120032-ryji`, with its one past-start booking refused. Smoke-check rooms are an accepted leftover (`docs/deploy.md`).
- The images `room-booking-dryrun-api` and `room-booking-dryrun-web` are built locally.

## Attempt 2: `deploy-20261218-1212`. DEPLOYED

- **Commit:** `7727413`, unchanged. The person set `TZ=America/New_York` in `.env`, matching the laptop.
- Every command was shown before it ran.

| # | Step | Command | Result |
|---|---|---|---|
| 1 | Name | `date +deploy-%Y%m%d-%H%M` | `deploy-20261218-1212` |
| 1 | Start db for the backup | `docker compose up -d --wait db` | db healthy |
| 1 | Backup | `mkdir -p backups`; `docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > backups/deploy-20261218-1212.sql` | exit 0, 4401 bytes, 3 `CREATE TABLE`, git-ignored |
| 2 | Build and start | `docker compose up -d --build` | db, api and web started |
| 3 | Health | `docker compose ps` | db healthy, api healthy, web up on `127.0.0.1:8080` |
| 4 | Smoke check | `backend/.venv/bin/python backend/scripts/smoke_check.py` | all 7 lines PASS, exit 0 |
| 5 | Time zone | `docker compose exec -T api date`; `date` | both `12:13:17 EST` |
| 6 | Database guard | `docker compose exec -T api python scripts/pg_overlap_check.py` | PASS, exit 0 |
| 7 | Look | the person opened `http://localhost:8080` | "API connected" (the person's answer: "yes it shows") |
| 8 | Mark good | `git tag -a deploy-20261218-1212 -m "deployed"`; `git tag -f deployed` | both tags on `7727413`, local only, not pushed |
| + | Data check | `docker compose restart`, then `GET /api/rooms` | all healthy again; both `smoke-` rooms still listed |
| + | Recovery check | `docker compose stop api`, `GET /api/health`, `docker compose start api`, `GET /api/health` | 503 `{"detail": "API not reachable."}` while stopped; `{"status":"ok"}` as soon as `api` was healthy; `web` not restarted |

**State now:** the app is running on `http://localhost:8080` (this laptop only, `WEB_BIND=127.0.0.1`). `deployed` = `deploy-20261218-1212` = `7727413`.

**Rollback drill:** not run. There is no earlier good deploy to go back to. The first drill comes with the second deploy, following `rollback-runbook.md` §1. Attempt 1 did exercise the "first deploy failed" path (§3) for real.

## Sources

- `operation/deployment-pipeline/cd-config.md`, `operation/deployment-pipeline/deployment-strategy.md`, `operation/deployment-pipeline/rollback-runbook.md`
- `construction/build-and-test/test-results.md`
- `docs/deploy.md`
