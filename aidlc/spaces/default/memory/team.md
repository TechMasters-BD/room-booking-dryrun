# Team-Level Rules

> This team's affirmed practices and corrections. Loaded after `org.md` as
> strict-additive guidance.
> Populated by the practices-discovery affirmation gate. Edit at the gate,
> not directly.

## Way of Working

We work trunk-based on one branch, `main`, with no long-lived branches. Work is
committed straight on `main` on the mob laptop, and each piece of work lands as
one squash commit, so `main` stays a straight line that matches the delivery
plan step by step. Claude cannot push to GitHub here: a person pushes `main`
when the team is ready.

- **Integration branch**: main
- **Changes reach main**: by direct push
- **Commits**: one squash commit per piece of work, committed locally on `main`
- **Push**: done by a person, never by the AI

## Walking Skeleton

We build a thin end-to-end slice first. The skeleton is unit U1 and includes the
backend and frontend projects, the Makefile with `make verify`,
`GET /api/health` returning `{"status": "ok"}` with the "API connected" badge,
all database tables (rooms and bookings), the create and list rooms API and the
Rooms page. `make verify` must pass at its checkpoint.

- **Skeleton**: on
- **Skeleton unit**: U1, built through every per-unit stage, including Code
  Generation, before any later unit starts
- **Proof it works**: `make verify` passes at the U1 checkpoint, and the team
  approves the checkpoint

## Testing Posture

We write tests first for every behaviour, as part of every piece of work, never
as a later clean-up.

- **Methodology**: tdd
- **Ordering**: For each behaviour, write a failing test before the code that makes it pass, then run it.
- **Methodology evidence**: the team chose tests first in the interview (Q3, answer A), matching `docs/technical-environment.md` § Rules ("Write the test first for every behaviour").
- **Coverage**: no coverage minimum for this workshop app; the existing suite stays green.
- **Assertions are fixed**: never change an existing assertion to make a test pass (also a hard rule in `discovered-rules.md`).
- **Tools**: pytest (with httpx) for the backend; Vitest and Testing Library for the frontend.
- **One check for everything**: `make verify` (ruff, backend tests, frontend tests, frontend build) must pass before work lands on `main`.
- **Booking rule**: the no-overlap rule is tested against the database itself (two overlapping inserts, the second refused), not only a Python pre-check.

## Guard Policy

<!-- Affirmed by the team. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless project.md or the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

We have one deployed environment and no cloud account. CI on GitHub Actions
runs `make verify` and builds both Docker images on every push. A person
deploys by hand with Docker Compose on the mob laptop (PostgreSQL, the API, and
nginx serving the frontend on port 8080) after work lands on `main` and CI is
green.

- **Environments**: development (SQLite, `make backend` + `make frontend`) and
  one Docker Compose deploy on the mob laptop (PostgreSQL via `DATABASE_URL`).
  No separate staging or production.
- **When we deploy**: manually, by a person, after work lands and CI is green.
  No automatic deploy on merge.
- **Smoke check**: `GET /api/health` through nginx on port 8080 returns
  `{"status": "ok"}` and the page shows "API connected".
- **Rollback**: redeploy the previous `main` commit with Docker Compose.
  Database changes are kept additive so an older build still runs against the
  current schema.

## Code Style

We use ruff check for the Python code and nothing else: no formatters, no
frontend linter.

- **Linter**: `ruff check` for the backend (configured in
  `backend/pyproject.toml`); a lint failure fails `make verify` and CI.
- **Formatters**: none (no `ruff format`, no Prettier).
- **Naming**: language idiomatic: snake_case in Python; camelCase for
  JavaScript variables and PascalCase for React components.
- **Layout**: every route lives in `backend/roombooker/api.py` under `/api`;
  only `backend/roombooker/db.py` talks to the database; all styles in
  `frontend/src/styles.css`.
- **User-facing text**: plain English strings in the code. This app is not
  multilingual: no language files and no CI check for hard-coded strings. The
  team chose this for this workshop app (Q6, answer C), deliberately setting
  aside the person's general preference that every app be multilingual from the
  start.
## Forbidden

<!-- Team-specific forbidden patterns -->

## Mandated

<!-- Team-specific mandates -->

## Corrections

<!-- Self-learning loop appends here. -->
