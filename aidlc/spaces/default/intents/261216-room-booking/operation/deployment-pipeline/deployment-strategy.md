# Deployment Strategy — Room Booker

## Target and promotion

There is one environment: Docker Compose on the mob laptop, with `db` (postgres:17.6), `api` and `web` (nginx on port 8080). Development runs on SQLite with `make backend` and `make frontend`, and no artifact moves from it to the deploy. Every deploy is built from a `main` commit that CI passed, so nothing is promoted between environments (team.md Deployment).

| From | To | Gate | Who |
|---|---|---|---|
| a commit on `main` | pushed to GitHub | local `make verify` passes | a person (the AI never pushes) |
| a pushed commit | deployable | CI green: G1–G7 in `construction/ci-pipeline/quality-gates.md` | GitHub Actions |
| a deployable commit | deployed | the person decides to deploy; backup taken; `docker compose up -d --build` | a person |
| deployed | kept (tagged good) | G8: every `smoke_check.py` line PASS, "API connected" seen, `pg_overlap_check.py` PASS | a person |

Approval for this deploy is the person at the laptop. There is no second approver, because team.md names no tech lead or product-owner sign-off for this workshop app.

## Strategy: recreate

`docker compose up -d --build` rebuilds the images and replaces any container whose image or configuration changed. The `pgdata` volume is kept.

- **Why recreate:** there is one laptop and one copy of each service. Blue/green would need a second database or a shared one plus a traffic switch, and canary would need traffic and metrics. Neither fits here.
- **Downtime:** a few seconds while `api` restarts and passes its health check. `web` keeps serving the page, and nginx answers `/api` with 503 `{"detail": "API not reachable."}` until the API is back. This is accepted for an office booking app.
- **Schema:** the API upgrades the schema itself at start-up, and the changes are additive only. An older build still runs on the newer schema, with a warning in the log, so a rollback never needs a database downgrade.
- **Feature flags:** none. Every unit was complete when it landed (`construction/build-and-test/build-and-test-summary.md`).

## Marking what is deployed (Q1 = A)

- Each deploy that passes the smoke check gets a local annotated tag `deploy-YYYYMMDD-HHMM` on the commit it ran.
- A moving tag, `deployed`, is forced onto that same commit. So `deployed` always means "the last commit that passed the smoke check".
- The tag is made **after** the smoke check passes. A failed deploy therefore never moves `deployed`, and rollback just goes back to `deployed`.
- Tags stay local. A person may push them (`git push origin --tags`), and the AI never does.

## Backup before every deploy (Q3 = A)

- Before `docker compose up`, if `db` is running, run `pg_dump` into `backups/<name>.sql`, where `<name>` is the deploy name chosen for this run.
- `backups/` is git-ignored, and the dumps never leave the laptop.
- The first deploy has no database yet, so it has no backup.
- Old dumps are removed by hand. There is no automatic clean-up in this workshop app.

## Rollback trigger (Q2 = A)

Roll back at once, with no fix forward, when any of these happens:

- any `smoke_check.py` line is FAIL, or it exits non-zero;
- the page does not show "API connected";
- `pg_overlap_check.py` does not print PASS;
- `docker compose ps` does not reach `db` healthy, `api` healthy and `web` running within about 2 minutes.

Find the cause afterwards, on a fix commit that goes through CI again. The steps are in `rollback-runbook.md`.

## Sources

- `construction/ci-pipeline/ci-config.md`, `construction/ci-pipeline/quality-gates.md`
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`, `construction/u5-packaging/infrastructure-design/cicd-pipeline.md`
- `construction/u1-skeleton/infrastructure-design/infrastructure-specification.md` … u4 (SQLite in development; the U2 PostgreSQL hand-off)
- `docs/deploy.md`, `docker-compose.yml`
- `operation/deployment-pipeline/deployment-pipeline-questions.md`: Q1 = A, Q2 = A, Q3 = A
- team.md: Deployment, Way of Working
