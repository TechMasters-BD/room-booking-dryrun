# Unit Test Instructions — U4 `u4-availability`

## Framework setup

- Backend: pytest with FastAPI's test client (httpx) in `backend/.venv`, from `make setup`. U1's `conftest.py` fixture gives each test its own temporary SQLite file.
- Frontend: Vitest with jsdom, Testing Library and jest-dom (U1 setup). `sessionStorage` is cleared after each test.
- Prerequisite: `make setup` has run once. No database server and no Docker are needed.

## Run this Unit's tests

Run each command from the workspace root.

Backend (U4):

```bash
cd backend && .venv/bin/python -m pytest tests/test_availability.py tests/test_availability_db.py tests/test_availability_api.py
```

Frontend (U4):

```bash
cd frontend && npx vitest run src/api.test.js src/times.test.js src/pages/DayPage.test.jsx src/pages/FindPage.test.jsx src/components/DaySlots.test.jsx src/components/RoomFinder.test.jsx
```

Before any U4 test file exists, pytest and Vitest report the files as missing. That is the expected first Red.

The whole project check stays `make verify`. For PostgreSQL, CI's `postgres` job runs `backend/scripts/pg_overlap_check.py`, which now includes the day-view and finder checks.

## Expected coverage targets

There is no coverage floor; the team set no coverage minimum. The target is one test per U4 rule or acceptance criterion (about 40, listed in the plan). The existing suite stays green with no assertion changed.

## Mocking and stubbing

- Backend: tests use real SQLite files and no database mocks.
  - The clock is `api.now`, replaced in tests and fixed at 2026-12-21 09:05.
  - The day window and search times are passed in explicitly.
  - The statement-count test wraps the connection to count the statements it executes.
- Frontend: `fetch` is replaced with `vi.fn()` in each test (200, 201, 409, 422, 404 and a rejected promise).
  - The browser clock is fixed with `vi.setSystemTime`.
  - `sessionStorage` is set per test; with no name stored, the Find tests show the name form.

## Test data

Each test creates its own rooms: Atlas (10), Cove (6) and Boreal (12). It also creates its own bookings on 2026-12-20 to 2026-12-22 and on the DST dates 2027-03-28 and 2027-10-31. Nothing is shared between tests.
