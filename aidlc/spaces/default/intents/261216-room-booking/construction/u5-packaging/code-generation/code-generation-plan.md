# Code Generation Plan — U5 `u5-packaging` (Packaging and CI)

## Summary

- Builds: the Docker images for the API and the web app (nginx on 8080), `docker-compose.yml` with PostgreSQL, `.env.example`, the GitHub Actions workflow (`make verify`, PostgreSQL overlap check, image builds), the deploy smoke check script, and `docs/deploy.md` with the person's deploy steps
- Touches: `backend/Dockerfile`, `backend/.dockerignore`, `frontend/Dockerfile`, `frontend/.dockerignore`, `frontend/nginx.conf`, `docker-compose.yml`, `.env.example`, `.github/workflows/ci.yml`, `backend/scripts/smoke_check.py`, `backend/tests/test_smoke_check.py`, `docs/deploy.md` (all new). No app code changes. The person's files (`.gitignore`, `README.md`, `docs/technical-environment.md`, `docs/vision.md`, `.gitattributes`, `.aidlc-version`) stay unchanged: `.gitignore` already ignores `.env`
- Tests: about 10 pytest tests for the smoke check, written first against a fake HTTP transport; the Docker and CI files are checked by building and by `docker compose config` where Docker is installed here

Sources: `security-design.md` (U5 NFR Design, D1–D13) and its review; `infrastructure-specification.md`, `monitoring-design.md`, `cicd-pipeline.md` (U5 Infrastructure Design) and its review (2 Major, 6 Minor, answered below); `security-requirements.md`, `tech-stack-decisions.md`, `nfr-requirements-questions.md` (Q1 = A, Q2 = A); `contract-summary.md` (C1); `unit-of-work.md` (U5); `requirements.md`; U2's hand-off (`TZ`, `btree_gist`, `pg_overlap_check.py`); team Deployment practice; the Testing Contract (TDD, Minimal strategy, workshop scope).

Methodology: TDD for the one piece of code with behaviour (the smoke check): a failing test first, then the least code, then tidy. The Docker, Compose, nginx and CI files are configuration: each is checked right after it is written (build, `docker compose config`, YAML parse). Existing assertions are never changed.

Not done by the AI: no `docker compose up` deploy on the mob laptop, no push, no CI run (CI runs when a person pushes).

## Steps

### Step 1 — Test runner ready
- [x] Run the backend command from `unit-test-instructions.md` before the test file exists; record that pytest starts and reports the missing file; the rest of the suite is still green
- Stories: deploy smoke check (U5)

### Step 2 — Smoke check: Red
- [x] `backend/tests/test_smoke_check.py`, failing first, each test giving `smoke_check.run(base_url, client)` an `httpx.Client` on an `httpx.MockTransport` with canned answers and a fixed laptop clock:
  1. all good → every check PASS, exit code 0
  2. `/api/health` answers `{"status": "down"}` → health FAIL, exit code 1
  3. `/api/rooms` answers HTML → rooms FAIL
  4. unknown `/api/...` path answers without `detail` → JSON-errors FAIL
  5. `/` without the app's root element → page FAIL
  6. the past-start booking (the quarter hour before now) is sent with `X-User: smoke-check`, a 15-minute end, and expects 422 "A booking cannot start in the past." → PASS; 201 → time-zone FAIL ("API clock is behind")
  7. the next-quarter booking (or the one after, if the next is under 2 minutes away) expects 201 → PASS; 422 past-start → time-zone FAIL ("API clock is ahead")
  8. connection refused → every check FAIL with "API not reachable", exit code 1, no traceback
  9. the room name is `smoke-YYYYMMDD-HHMMSS-<4 random letters>` and is printed, so it can be spotted later
- [x] Run; record the failing output

### Step 3 — Smoke check: Green and Refactor
- [x] `backend/scripts/smoke_check.py`: `run(base_url, client, now)` returns a list of `(name, ok, detail)`; `main()` reads `--base-url` (default `http://localhost:8080`), uses `httpx` only, prints `PASS`/`FAIL` lines, exits 0 or 1. One test room and two bookings are left behind per run (rooms cannot be deleted; accepted and written in `docs/deploy.md`)
- [x] Run; green; ruff clean; tidy

### Step 4 — API image
- [x] `backend/Dockerfile`: `python:3.12-slim`; `apt-get install -y --no-install-recommends tzdata`; copy `pyproject.toml`, `roombooker/`, `scripts/`; `pip install --no-cache-dir '.[postgres]'`; user `app`; `CMD ["uvicorn", "roombooker.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]`
- [x] `backend/.dockerignore`: `.venv`, `*.db`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `*.egg-info`, `tests`, `.env`
- [x] Check: `docker build backend` if Docker is installed here; otherwise record "not run here; CI builds it"

### Step 5 — Web image and nginx
- [x] `frontend/nginx.conf` copied to `/etc/nginx/conf.d/default.conf`: `listen 8080`; `resolver 127.0.0.11 valid=10s ipv6=off;`; `location /api/ { set $api http://api:8000; proxy_pass $api; proxy_intercept_errors off; error_page 502 503 504 = @api_down; }`; `location @api_down { default_type application/json; return 503 '{"detail": "API not reachable."}'; }`; `location / { root /usr/share/nginx/html; try_files $uri /index.html; }`
- [x] `frontend/Dockerfile`: stage 1 `node:24-slim`, `npm ci`, `npx vite build`; stage 2 `nginxinc/nginx-unprivileged:1.29-alpine` with `dist/` and the config
- [x] `frontend/.dockerignore`: `node_modules`, `dist`, `.env`
- [x] Check: `docker build frontend` if Docker is installed here; otherwise record it

### Step 6 — Compose and `.env.example`
- [x] `docker-compose.yml`: services `db`, `api`, `web` as in `infrastructure-specification.md`; `${POSTGRES_USER:?…}`, `${POSTGRES_DB:?…}`, `${POSTGRES_PASSWORD:?…}`, `${TZ:?…}` guards; `db` health check `["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]`; `api` health check with Python `urllib` on `/api/health`; `depends_on` with `service_healthy`; `restart: unless-stopped`; volume `pgdata`; only `web` publishes `${WEB_BIND:-127.0.0.1}:8080:8080`
- [x] `.env.example`: names and safe values only (`POSTGRES_PASSWORD=` empty), with the letters-and-digits note and the "set once, when the volume is first created" note
- [ ] Check: `docker compose --env-file .env.example config` fails with the password message; with a throwaway env file holding a test password it prints the resolved file (the throwaway file is deleted after). If Docker is not installed here, record it

### Step 7 — CI workflow
- [x] `.github/workflows/ci.yml`: `on: [push, workflow_dispatch]`; `permissions: contents: read`; jobs `verify` (Python 3.12, Node 24, `make setup`, `make verify`), `postgres` (service `postgres:17.6` with `ports: ["5432:5432"]`, health options, `POSTGRES_PASSWORD: ci-only-password`; `pip install './backend[postgres]'`; `DATABASE_URL=postgresql://postgres:ci-only-password@localhost:5432/postgres python backend/scripts/pg_overlap_check.py`), `images` (`docker build backend` and `docker build frontend`, no push)
- [x] Check: the file parses as YAML with PyYAML if it is already in `backend/.venv` (nothing is installed for this); otherwise read it through once and record that; CI proves it on the first push

### Step 8 — Deploy notes
- [x] `docs/deploy.md`: prerequisites (`make setup` once, for the smoke check's venv); first-time `.env`; `docker compose up -d --build`; wait for healthy; run `backend/.venv/bin/python backend/scripts/smoke_check.py`; `docker compose exec api date` beside `date`; `docker compose exec api python scripts/pg_overlap_check.py`; recovery check: `docker compose stop api`, open `/api/health` and expect 503 `{"detail": "API not reachable."}`, `docker compose start api`, wait for healthy, `/api/health` is ok again without restarting `web`; data check after `docker compose restart`; rollback; `pg_dump` backup; changing the password later; `WEB_BIND`
- [x] The smoke check's leftovers (one `smoke-…` room and two bookings per run) are written down as accepted

### Step 9 — Whole check
- [x] `make verify` passes (ruff, all backend tests including the new smoke-check tests, frontend tests, build)
- [x] `git status` shows only the files listed in the Summary as new; no person's file changed; no `.env` file present

### Step 10 — Records
- [x] `code-summary.md` (what was built, what was and was not run here, the deploy hand-off to the person), `traceability.json`, `source-manifest.json`

## Testing Contract

```json
{
  "version": 1,
  "methodology": "tdd",
  "source": "team",
  "ordering": "For each behaviour, write a failing test before the code that makes it pass, then run it.",
  "scope": "workshop",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "We write tests first for every behaviour, as part of every piece of work, never\nas a later clean-up.\n\n- **Methodology**: tdd\n- **Ordering**: For each behaviour, write a failing test before the code that makes it pass, then run it.\n- **Methodology evidence**: the team chose tests first in the interview (Q3, answer A), matching `docs/technical-environment.md` § Rules (\"Write the test first for every behaviour\").\n- **Coverage**: no coverage minimum for this workshop app; the existing suite stays green.\n- **Assertions are fixed**: never change an existing assertion to make a test pass (also a hard rule in `discovered-rules.md`).\n- **Tools**: pytest (with httpx) for the backend; Vitest and Testing Library for the frontend.\n- **One check for everything**: `make verify` (ruff, backend tests, frontend tests, frontend build) must pass before work lands on `main`.\n- **Booking rule**: the no-overlap rule is tested against the database itself (two overlapping inserts, the second refused), not only a Python pre-check."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "tdd",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - Red: write the failing tests and record the failing command output.",
      "Data model / database behavior - Green: implement only enough behavior to pass.",
      "Data model / database behavior - Refactor: improve the implementation while tests stay green.",
      "Repository / data access - Red: write the failing tests and record the failing command output.",
      "Repository / data access - Green: implement only enough behavior to pass.",
      "Repository / data access - Refactor: improve the implementation while tests stay green.",
      "Business logic - Red: write the failing tests and record the failing command output.",
      "Business logic - Green: implement only enough behavior to pass.",
      "Business logic - Refactor: improve the implementation while tests stay green.",
      "API / endpoint - Red: write the failing tests and record the failing command output.",
      "API / endpoint - Green: implement only enough behavior to pass.",
      "API / endpoint - Refactor: improve the implementation while tests stay green.",
      "Frontend behavior - Red: write the failing tests and record the failing command output.",
      "Frontend behavior - Green: implement only enough behavior to pass.",
      "Frontend behavior - Refactor: improve the implementation while tests stay green.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:38aaf09ea87976d9d9cc29f9c75c50028d807a87716486b218d83f464c02a9bf",
  "contract_sha256": "sha256:2c8594cc4857bd4b6e8daeddacde358a06f261a6ad9e1849dce21ca842341215"
}
```
