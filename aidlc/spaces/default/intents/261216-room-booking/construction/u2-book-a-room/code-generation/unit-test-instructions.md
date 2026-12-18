# Unit Test Instructions — U2 `u2-book-a-room`

## Framework setup

- Backend: pytest with FastAPI's test client (httpx) in `backend/.venv`, as set up by U1's `make setup`. Each test gets its own temporary SQLite file from U1's `conftest.py` fixture (`ROOMBOOKER_DB_PATH`).
- Frontend: Vitest with jsdom, Testing Library and jest-dom, configured in `frontend/vite.config.js` (U1). `sessionStorage` comes from jsdom and is cleared after each test.
- Prerequisite: `make setup` has run once. No database server, no Docker.

## Run this Unit's tests

Run each command from the workspace root.

Backend (U2 only, plus the one U1 test U2 changes):

```bash
cd backend && .venv/bin/python -m pytest tests/test_bookings.py tests/test_booking_db.py tests/test_booking_api.py tests/test_db.py::test_migrate_runs_on_a_newer_stored_version_with_a_warning
```

Frontend (U2 only):

```bash
cd frontend && npx vitest run src/name.test.js src/api.test.js src/components/NameGate.test.jsx src/pages/BookPage.test.jsx
```

Both commands run after plan Step 1; before a U2 test file exists, pytest and Vitest report the missing files, which is the expected first Red.

The whole project check stays `make verify`.

PostgreSQL (by hand, U5, not part of these commands): `cd backend && DATABASE_URL=postgresql://... .venv/bin/python scripts/pg_overlap_check.py` after `pip install -e '.[postgres]'`.

## Expected coverage targets

No coverage floor: the team set no coverage minimum. The target is one test per U2 rule or acceptance criterion (about 40, listed in the plan), and the existing suite stays green.

## Mocking and stubbing

- Backend: no database mocks; real SQLite files. The clock is a function (`api.now`, and the `now` argument of `bookings.clean_booking`) that tests replace with a fixed 2026-12-21 14:05. Concurrency tests use real threads and a `threading.Barrier`.
- Frontend: `fetch` replaced with `vi.fn()` per test (201, 409, 422 responses and a rejected promise); `sessionStorage` set per test.

## Test data

Rooms "Atlas" (8) and "Boreal" (12) created inside each test; bookings on 2026-12-22 unless the test is about the clock. Nothing is shared between tests.
