# CD Configuration — Room Booker

No CD service is involved: there is no cloud account, and the team deploys by hand (team.md Deployment). This "pipeline" is the fixed sequence of commands a person runs on the mob laptop. CI is the only automated part (`construction/ci-pipeline/ci-config.md`).

## Inputs

- a `main` commit whose GitHub Actions run is green (jobs `verify`, `postgres` and `images`);
- `.env` on the laptop, copied from `.env.example`, with a password made of letters and digits only (`docs/deploy.md`);
- `backend/.venv` from `make setup`, needed for the smoke check.

## Deploy sequence

Run every command from the workspace root.

| # | Step | Command | Pass |
|---|---|---|---|
| 1 | Get the commit | `git checkout main` then `git pull` | the commit's CI run is green |
| 2 | Name this deploy | `name=deploy-$(date +%Y%m%d-%H%M)` | — |
| 3 | Back up (skip on the first deploy) | `mkdir -p backups` then `docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "backups/$name.sql"` | exit 0; file not empty |
| 4 | Build and start | `docker compose up -d --build` | exit 0 |
| 5 | Wait for health | `docker compose ps` | `db` healthy, `api` healthy, `web` running, within about 2 minutes |
| 6 | Smoke check | `backend/.venv/bin/python backend/scripts/smoke_check.py` | every line PASS, exit 0 |
| 7 | Time zone | `docker compose exec api date` and `date` | same local time |
| 8 | Database guard | `docker compose exec api python scripts/pg_overlap_check.py` | PASS. It deletes only the rows it made |
| 9 | Look | open `http://localhost:8080` | "API connected" |
| 10 | Mark good | `git tag -a "$name" -m "deployed"` then `git tag -f deployed` | both tags on `HEAD` |

If step 4, 5, 6, 8 or 9 fails, stop and follow `rollback-runbook.md`. Do not run step 10.

The data check (`docker compose restart`, then the rooms are still listed) and the recovery check (stop `api`, get 503 JSON, start it, get `{"status": "ok"}`) stay in `docs/deploy.md`. They are run after a deploy that changed nginx or Compose.

## Code changes this needs (made in Deployment Execution, not here)

- `docs/deploy.md`: add step 2 (name), step 3 (backup before every deploy) and step 10 (tags), and point the Rollback section at `deployed` and at `rollback-runbook.md`.
- `.gitignore`: add `backups/`. The person approved this in the summary for this stage (Q3 = A). It is the only change to that file.

## What the run leaves behind

- `backups/deploy-*.sql`: one dump per deploy, on the laptop only.
- local tags `deploy-*`, and `deployed` on the current good commit.
- one `smoke-…` room per smoke run, which is accepted (`docs/deploy.md`, "Smoke check leftovers").

## Sources

- `construction/ci-pipeline/ci-config.md`, `construction/ci-pipeline/quality-gates.md`
- `construction/u5-packaging/infrastructure-design/cicd-pipeline.md`, `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `docs/deploy.md`, `docker-compose.yml`, `backend/scripts/smoke_check.py`, `backend/scripts/pg_overlap_check.py`
- `operation/deployment-pipeline/deployment-pipeline-questions.md`
