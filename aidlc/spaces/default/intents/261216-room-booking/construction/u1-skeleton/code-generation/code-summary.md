# Code Summary — U1 `u1-skeleton` (walking skeleton)

Built from the approved `code-generation-plan.md` (Steps 1–14 by the developer, tests first; Step 15 records here).

## How to run

| Command | Does |
|---|---|
| `make setup` | `backend/.venv` from `backend/pyproject.toml` with the `dev` extra; `npm ci` in `frontend/` |
| `make backend` | API on `localhost:8000` (uvicorn, reload, `--no-access-log`), SQLite file `backend/roombooker.db` |
| `make frontend` | Vite on `localhost:5173`, `/api` proxied to `:8000` |
| `make test` | backend tests |
| `make verify` | ruff check, pytest, vitest run, vite build — stops at the first failure |

## Files

- Root: `Makefile`
- Backend: `backend/pyproject.toml`; `backend/roombooker/__init__.py`, `api.py` (routes, error handlers, request log), `db.py` (only database module: `DATABASE_URL`, connections, schema steps, SQL), `rooms.py` (pure room input rules); `backend/tests/conftest.py`, `test_db.py`, `test_rooms.py`, `test_api.py`
- Frontend: `frontend/package.json`, `package-lock.json`, `vite.config.js`, `index.html`; `src/main.jsx`, `App.jsx`, `api.js`, `styles.css`; `src/components/ApiBadge.jsx`, `TopBar.jsx`, `RoomForm.jsx`; `src/pages/RoomsPage.jsx`; tests `src/api.test.js`, `src/components/ApiBadge.test.jsx`, `src/pages/RoomsPage.test.jsx`; helpers `src/test/setup.js`, `src/test/fetchMock.js`
- Written by `pip install -e`: `backend/roombooker.egg-info/` (not git-ignored; see below)

## Key implementation decisions

- Plain SQL only. Statements are written with `?` and switched to `%s` for psycopg in one function (`sql()`); bound parameters everywhere.
- Schema: `schema_version` plus numbered add-only steps. Step 1 creates `rooms (id, name, name_key unique, capacity 1–1000)` and `bookings (id, room_id → rooms, user_name, start_at, end_at, check end_at > start_at)`; TEXT times on SQLite, `timestamp without time zone` on PostgreSQL. SQLite migrations run in `BEGIN IMMEDIATE`; PostgreSQL takes `pg_advisory_xact_lock` before creating `schema_version`. A stored version newer than the build stops start-up.
- SQLite connections run in autocommit with explicit `BEGIN`, and `PRAGMA foreign_keys = ON` on each.
- `name_key` = trimmed name, `str.casefold()`. Only a unique violation becomes `DuplicateRoomName` → 409.
- `POST /api/rooms` reads the raw body and validates with `rooms.clean_room` (plain English messages); a `RequestValidationError` handler remains as designed.
- The request-log middleware logs `METHOD path status Nms` (no query, no body) and turns unexpected errors into the 500 `{"detail": "Something went wrong."}`; an `Exception` handler stays as backstop.
- Frontend: plain JavaScript and plain CSS; the new room is added to the list and re-sorted locally by lowercase name.

## Tests

- Backend: 47 passed (test_db 12, test_rooms 24, test_api 11; parametrized cases).
- Frontend: 16 passed in 3 files.
- `make verify`: passed (ruff "All checks passed!", 47 + 16 tests, vite build), re-run by the conductor after the build.
- Red runs recorded by the developer before each Green: Step 3 `ImportError: cannot import name 'db'`; Step 6 `AttributeError: ... no attribute 'create_room'`; Step 8 `ModuleNotFoundError: roombooker.rooms`; Step 10 `ModuleNotFoundError: roombooker.api`; Step 12 Vitest `Failed to resolve import`.
- Speed by hand (P1.1), 510 rooms, 10 calls each: worst health 2.7 ms, list 9.2 ms, create 26.8 ms.

## Tests not executed in this stage

- The PostgreSQL path (schema step 1 on PostgreSQL, advisory lock, psycopg error mapping): no PostgreSQL here and the `postgres` extra is not installed by `make setup`; first exercised in U5's Compose deploy.
- Start-up failure (bad `DATABASE_URL`, unreachable database): designed as a by-hand check; not run.

## Deviations from the plan

1. `Makefile` `backend` target adds `--no-access-log` so only our one request line is logged (O1.1, O1.3).
2. Extra test helper `frontend/src/test/fetchMock.js` (shared fetch stubs).
3. `[tool.ruff.lint.isort] known-first-party = ["roombooker"]` in `pyproject.toml`.
4. Rooms load error shows exactly "Could not load rooms." (as the functional design says; the mockup showed the detail after it).

## Open points for the team

- `backend/roombooker.egg-info/` is not covered by `.gitignore` (the person's file, left unchanged): add `*.egg-info/` there or leave the folder out of the U1 commit.
- Starlette warns that its test client's use of `httpx` is deprecated (suggests `httpx2`); kept `httpx` per the project rule. Only a warning today.

## Hand-off to U5

- Stable targets: `make setup`, `make verify`.
- Exact pins in `backend/pyproject.toml` and `frontend/package-lock.json` (fastapi 0.168.3, uvicorn 0.58.0, pytest 9.2.0, httpx 0.29.0, ruff 0.17.8, psycopg[binary] 3.3.10 in the `postgres` extra; react 18.3.1, vite 8.4.4, vitest 5.1.2).
- `DATABASE_URL`: unset → SQLite; `postgresql://...` → PostgreSQL; the deploy image installs `.[postgres]`.
- Schema changes only as new numbered steps in `db.py`; U2's no-overlap guard is step 2.
- "Commit only after `make verify` passes" is a team convention until U5's GitHub Actions workflow enforces it on push.
