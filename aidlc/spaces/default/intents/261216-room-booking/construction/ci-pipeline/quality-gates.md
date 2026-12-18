# Quality Gates — Room Booker

A gate blocks if it fails. Here, blocking means CI shows red on the pushed commit, and the person does not deploy that commit (team.md, Deployment: "after work lands on `main` and CI is green"). There is no merge button to block, because work is committed straight to `main` and pushed by a person.

| # | Gate | Pass criterion | Where it runs | Blocks | Source |
|---|---|---|---|---|---|
| G1 | Lint | `ruff check` reports 0 errors in `backend/` | CI `verify` (`make verify`, step 1) and locally | yes | team.md Code Style |
| G2 | Backend tests | every pytest test passes, including the SQLite database-level overlap tests (two overlapping inserts, the second refused) | CI `verify` (`make verify`, step 2) | yes | team.md Testing Posture |
| G3 | Frontend tests | every vitest test passes | CI `verify` (`make verify`, step 3) | yes | team.md Testing Posture |
| G4 | Frontend build | `vite build` succeeds | CI `verify` (`make verify`, step 4) | yes | team.md Testing Posture |
| G5 | PostgreSQL rule | `pg_overlap_check.py` prints PASS and exits 0 against postgres:17.6 | CI `postgres` | yes | project.md Mandated (database enforces no overlap on SQLite **and** PostgreSQL) |
| G6 | Deploy config | `docker compose --env-file .env.example config -q` exits 0 | CI `images` (new in this stage) | yes | u5 S5.1; ci-pipeline Q1 = A |
| G7 | Images build | `docker build` of `backend` and `frontend` both succeed | CI `images` | yes | team.md Deployment |
| G8 | Smoke after deploy | `GET /api/health` through nginx on 8080 returns `{"status": "ok"}`, and the page shows "API connected" | done by hand after `docker compose up` (Deployment Execution), not in CI (Q2 = B) | yes, for the deploy | team.md Deployment |

## Not gated, and why

- **Coverage:** none. Team.md sets no coverage floor for this workshop app, and the workshop scope adds none.
- **Security scanning (SAST, dependency audit):** none. The team chose ruff only and no other tools (team.md Code Style), and adding a scanner was not asked for. The workflow has no secrets and only `contents: read`.
- **Hard-coded strings and missing language keys:** none. The team chose plain English for this app (team.md Code Style, Q6 = C), which deliberately sets aside the general multilingual rule.
- **Formatting:** none (no `ruff format`, no Prettier) by team choice.

## Fixed rules the gates rely on

- An existing test assertion is never changed to make a gate pass (project.md Forbidden, enforced by a hook).
- A gate is never weakened or skipped to get a green run. A red run is fixed at its cause.

## Build and Test commands enforced

Build and Test recorded `make setup` followed by `make verify`, plus `pg_overlap_check.py` with `DATABASE_URL` set (`construction/build-and-test/test-results.md`). CI runs exactly these commands: G1–G4 in `verify` and G5 in `postgres`.

## Sources

- `.github/workflows/ci.yml`, `Makefile`
- `construction/build-and-test/build-and-test-summary.md`, `construction/build-and-test/test-results.md`
- `construction/u1-skeleton/code-generation/code-summary.md` … `construction/u5-packaging/code-generation/code-summary.md`
- `construction/ci-pipeline/ci-pipeline-questions.md`
- team.md, project.md
