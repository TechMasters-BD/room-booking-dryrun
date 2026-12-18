# CI/CD Pipeline — U4 `u4-availability`

Sources: `reliability-design.md` (R5 PostgreSQL checks, R6 one check), `performance-design.md`, `security-design.md`, team practices (`make verify`, CI on every push, a person deploys and pushes), `.github/workflows/ci.yml` as built in U5.

The workflow file does not change. U4 work rides the three existing jobs:

| Stage | Job | What U4 adds | Gate |
|---|---|---|---|
| Lint + unit tests + build | `verify` (`make verify`) | U4 pytest files (pure slot function, input checks, routes, SQL injection, log line) and Vitest files (Day and Find pages, API calls, top bar links) | job fails on any failure |
| PostgreSQL behaviour | `postgres` (`pg_overlap_check.py` against postgres:17.6) | a day-view clipping check (23:00 → 00:30 seen from the next day as booked 00:00–00:30, times in API form) and a finder touching-booking check | job fails if either check fails |
| Images | `images` | nothing new; both images rebuild with the new code | build must succeed |

## Order of work (TDD)

1. Write each failing test, run it, then the code; `make verify` locally before the commit lands on `main`.
2. Extend `pg_overlap_check.py`; it cannot run locally without PostgreSQL, so CI's `postgres` job is its first run (as in U3).

## Deploy and rollback

- Deploy: unchanged. A person pulls `main` after CI is green and runs `docker compose up -d --build` on the mob laptop.
- Rollback: redeploy the previous `main` commit. U4 adds no schema step, so an older build runs against the same database.
- Secrets: none added; the CI PostgreSQL password stays the CI-only value already in the workflow.
