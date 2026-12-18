# Code Generation Plan — U1 `u1-skeleton` (walking skeleton)

## Summary

- Builds: the walking skeleton — backend and frontend projects, Makefile with `make verify`, `GET /api/health` and the API badge, schema step 1 (rooms and bookings tables), create and list rooms API, top bar and Rooms page
- Touches: `Makefile`, `backend/` (`pyproject.toml`, `roombooker/__init__.py`, `api.py`, `db.py`, `rooms.py`, `tests/`), `frontend/` (`package.json`, `package-lock.json`, `vite.config.js`, `index.html`, `src/`)
- Tests: about 30 written first — 21 pytest (database, room rules, API) and 9 Vitest + Testing Library (api helper, badge, Rooms page)

Sources: `functional-spec.md`, `rules.md`, `entities.md` (U1 Functional Design); the six U1 NFR Requirements and NFR Design files; `infrastructure-specification.md` and `cicd-pipeline.md` (U1 Infrastructure Design); `contract-summary.md` (C1, C2); `unit-of-work.md`; `requirements.md`; `docs/technical-environment.md`; the Testing Contract (TDD, Minimal strategy, workshop scope).

Methodology: TDD. For every behaviour a failing test is written and run first, then the least code that passes, then a tidy-up while green. Existing assertions are never changed to make a test pass.

## Steps

### Step 1 — Project structure and configuration skeleton
- [x] `backend/pyproject.toml`: package `roombooker`; runtime dependencies `fastapi`, `uvicorn`; extras `dev` = `pytest`, `httpx`, `ruff`, and `postgres` = `psycopg[binary]` (used only when `DATABASE_URL` is a PostgreSQL URL; installed by the U5 deploy image, not by `make setup`); exact version pins; ruff config (`[tool.ruff]`, line length 100, rules E, F, I, B); pytest config (`testpaths = ["tests"]`)
- [x] `backend/roombooker/__init__.py`
- [x] `frontend/package.json` (scripts `dev`, `build`, `test` = `vitest run`; react 18, react-dom 18, vite, @vitejs/plugin-react, vitest, jsdom, @testing-library/react, @testing-library/jest-dom, @testing-library/user-event; exact pins) and `package-lock.json` from the first install
- [x] `frontend/vite.config.js`: React plugin; dev server port 5173; proxy `/api` → `http://localhost:8000`
- [x] `frontend/index.html`, `frontend/src/main.jsx`
- [x] `Makefile`: `setup` (venv with `python3.12` if installed else `python3`, `pip install -e 'backend[dev]'`, `npm ci` in `frontend/`), `backend` (uvicorn `roombooker.api:app --reload --port 8000`), `frontend` (Vite on 5173), `test` (pytest), `verify` (ruff check, pytest, vitest run, vite build; stops at the first failure)
- Stories: US1.1, US1.2, US5.1 (skeleton for all)

### Step 2 — Test runners ready before the first test
- [x] `backend/tests/conftest.py`: fixture giving each test its own temporary SQLite file through `ROOMBOOKER_DB_PATH`, and an `httpx`-based FastAPI test client
- [x] `vite.config.js` test section: environment `jsdom`, setup file `src/test/setup.js` (jest-dom matchers, `fetch` reset after each test)
- [x] Run both commands from `unit-test-instructions.md` with no tests yet and record that the runners start
- Stories: all U1

### Step 3 — Database behaviour: Red
- [x] `backend/tests/test_db.py`, failing first:
  1. starting creates `schema_version` (version 1), `rooms` and `bookings` (BR3.2, NFR5.2)
  2. starting twice on the same file works and keeps the data (NFR5.1, NFR5.2, AC1.2.3)
  3. a stored version above the build's last step stops start with a clear error (NFR5.2; review note on rollback)
  4. two rooms with the same `name_key` are refused by the database (BR1.3)
  5. capacity 0 and 1001 refused by the database check (BR1.2, S1.2)
  6. a booking with an unknown `room_id` is refused (foreign keys on, NFR5.3)
  7. a booking with `end_at <= start_at` is refused (BR3.3, NFR3.1)
- [x] Run; record the failing output
- Data-model elements named here (all asked for upstream):
  - table `schema_version` (`version`) — NFR Design Q2, `reliability-design.md`
  - table `rooms`: `id` (key), `name` (trimmed display name, FR1.1), `name_key` (unique, NFR Design Q3 / BR1.3), `capacity` (check 1–1000, BR1.2 / S1.2)
  - table `bookings`: `id` (key), `room_id` (references `rooms.id`, C2), `user_name` (C2), `start_at`, `end_at` (timestamp on PostgreSQL, ISO text on SQLite, BR3.3), check `end_at > start_at` (C2)
  - unique index on `rooms.name_key` (BR1.3) — also serves the sort by name (BR1.5)
- Stories: US1.1, US1.2

### Step 4 — Database behaviour: Green
- [x] `backend/roombooker/db.py`: `DATABASE_URL` handling (unset → SQLite at `ROOMBOOKER_DB_PATH` or `backend/roombooker.db`; `postgresql://` → psycopg; anything else stops start); `connect()` opening one connection per use, `PRAGMA foreign_keys = ON` on SQLite; `migrate()` running numbered add-only steps in one transaction (`BEGIN IMMEDIATE` on SQLite; on PostgreSQL a transaction-level advisory lock taken before `schema_version` is created, so two starting processes cannot race); step 1 DDL per engine; refusal when the stored version is newer
- [x] Run; all Step 3 tests pass
- Stories: US1.1, US1.2

### Step 5 — Database behaviour: Refactor
- [x] Tidy `db.py` (SQL kept as named constants per engine, placeholders `?` / `%s` chosen in one place); tests stay green

### Step 6 — Data access: Red
- [x] Add to `backend/tests/test_db.py`, failing first:
  8. `create_room(name, name_key, capacity)` returns id, name, capacity (BR1.4)
  9. `create_room` with an existing `name_key` raises `DuplicateRoomName` (BR1.3)
  10. `list_rooms()` returns rooms sorted by `name_key`, empty list when none (BR1.5)
- [x] Run; record the failing output
- Stories: US1.1, US1.2

### Step 7 — Data access: Green, then Refactor
- [x] `db.create_room`, `db.list_rooms`, `DuplicateRoomName` (integrity error mapped in `db.py` only); bound parameters only (S1.3)
- [x] Run green; tidy while green

### Step 8 — Room rules (business logic): Red
- [x] `backend/tests/test_rooms.py`, failing first:
  11. name is trimmed; `name_key` is the trimmed name Unicode case-folded ("ATLAS", " atlas " → "atlas"; "Ärzte" and "ärzte" equal) (BR1.3)
  12. missing, non-text or empty-after-trim name → "Room name is required." (BR1.1)
  13. name over 100 characters → "Room name must be at most 100 characters." (S1.1)
  14. capacity `true`, `2.5`, `"8"`, `0`, `1001`, missing → "Capacity must be a whole number from 1 to 1000." (BR1.2, S1.2)
- [x] Run; record the failing output
- Stories: US1.1

### Step 9 — Room rules: Green, then Refactor
- [x] `backend/roombooker/rooms.py`: pure functions `clean_room(body) -> (name, name_key, capacity)` raising `RoomInputError(message)`; no database, no framework
- [x] Run green; tidy while green

### Step 10 — API: Red
- [x] `backend/tests/test_api.py`, failing first:
  15. `GET /api/health` → 200 `{"status": "ok"}` (BR2.1, AC5.1.1)
  16. `POST /api/rooms` "Atlas"/8 → 201 with id, name, capacity; it appears in `GET /api/rooms` (AC1.1.1, BR1.4)
  17. empty name → 422 with `detail`; capacity 0 / 2.5 → 422 with `detail` (AC1.1.2, AC1.1.3)
  18. "atlas" after "Atlas" → 409 "A room with that name already exists." (AC1.1.4)
  19. `GET /api/rooms` empty → `[]`; "Boreal", "atlas" → sorted by name (AC1.2.1, AC1.2.2)
  20. body not JSON, or not an object → 422 `{"detail": "Request body must be a JSON object."}`; unknown path 404 and wrong method 405 have `{"detail": ...}` (NFR2.1)
  21. a forced database failure → 500 `{"detail": "Something went wrong."}` and the traceback is in the log, not the body; the request log line has method, path, status and ms and no body (NFR2.2, O1.1–O1.3)
- [x] Run; record the failing output
- Stories: US1.1, US1.2, US5.1

### Step 11 — API: Green, then Refactor
- [x] `backend/roombooker/api.py`: FastAPI app; start-up runs `db.migrate()`; routes `GET /api/health`, `GET /api/rooms`, `POST /api/rooms` (reads the raw JSON body and calls `rooms.clean_room`); exception handlers for validation, HTTP (404, 405, 409) and any other error; request-log middleware; no CORS middleware (S1.7)
- [x] Run green; tidy while green

### Step 12 — Frontend behaviour: Red
- [x] `frontend/src/api.test.js`, failing first:
  22. `getJson`/`postJson` return the body on 2xx and throw an error carrying `detail` on 4xx/5xx; network failure throws "API not reachable" (BR1.7, FR6.5)
- [x] `frontend/src/components/ApiBadge.test.jsx`:
  23. shows "Checking API", then "API connected" when health answers 200 `{"status": "ok"}` (AC5.1.2)
  24. shows "API not reachable" on network failure and on a 500 (AC5.1.3); has `role="status"`
- [x] `frontend/src/pages/RoomsPage.test.jsx`:
  25. "Loading rooms..." then the rooms with capacities (AC1.2.1)
  26. "No rooms yet. Add the first one below." when the list is empty (AC1.2.2)
  27. "Could not load rooms." when the list call fails (BR1.7)
  28. adding "Atlas"/8 shows it in the table, "Room Atlas added." and clears the form (AC1.1.1)
  29. a 409 shows the `detail` text and keeps what was typed (AC1.1.2, AC1.1.4)
  30. the top bar shows "Room Booker", the Rooms link marked current, and the badge (M0)
- [x] Run; record the failing output
- Stories: US1.1, US1.2, US5.1

### Step 13 — Frontend behaviour: Green, then Refactor
- [x] `frontend/src/api.js`, `src/components/ApiBadge.jsx`, `src/components/TopBar.jsx`, `src/components/RoomForm.jsx`, `src/pages/RoomsPage.jsx`, `src/App.jsx`; plain JavaScript; plain English text; `data-testid` on the form inputs, button and badge; labels tied to inputs; messages in `role="alert"` / `role="status"` regions
- [x] `frontend/src/styles.css`: all styles (top bar, badge with dot plus text, table, form, messages); layout works down to 360 px wide
- [x] Run green; tidy while green

### Step 14 — Build configuration and the one check
- [x] Run `make setup` and `make verify`; all four steps green
- [x] Start `make backend` and check `GET /api/health` by hand; ten calls of each U1 route under 200 ms (P1.1)
- Stories: all U1 (NFR4)

### Step 15 — Documentation and traceability
- [x] `code-summary.md` (what was built, how to run it, the U5 hand-off: stable `make setup` / `make verify`, lockfile and pins, `DATABASE_URL`, `postgres` extra, add-only schema steps with U2's guard as step 2; the PostgreSQL path is untested until U5), `traceability.json`, `source-manifest.json`
- Stories: all U1

## Story to step map

| Story | Steps |
|---|---|
| US1.1 Create a room | 3, 4, 6, 7, 8, 9, 10, 11, 12, 13 |
| US1.2 See the list of rooms | 3, 4, 6, 7, 10, 11, 12, 13 |
| US5.1 Know the app is connected | 10, 11, 12, 13, 14 |

## Notes

- `.gitignore` is the person's file and already covers `.venv/`, `*.db`, `node_modules/`, `dist/`, `.env`; it is left unchanged (it does not list `.env.*`; no such file is created).
- `README.md` and `docs/` are left unchanged; how to run the app goes in `code-summary.md`.
- No Docker, no CI workflow, no booking routes or name entry in U1.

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
