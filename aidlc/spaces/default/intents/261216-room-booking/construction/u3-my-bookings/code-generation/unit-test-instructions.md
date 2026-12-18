# Unit Test Instructions — U3 `u3-my-bookings`

## Framework setup

- Backend: pytest with FastAPI's test client (httpx) in `backend/.venv`, from `make setup`. Each test gets its own temporary SQLite file from U1's `conftest.py` fixture.
- Frontend: Vitest with jsdom, Testing Library and jest-dom (U1 setup). `sessionStorage` is cleared after each test.
- Prerequisite: `make setup` has run once. No database server, no Docker.

## Run this Unit's tests

Run each command from the workspace root.

Backend (U3, plus U2's API test file, which gains one regression test):

```bash
cd backend && .venv/bin/python -m pytest tests/test_my_bookings.py tests/test_my_bookings_db.py tests/test_my_bookings_api.py tests/test_booking_api.py
```

Frontend (U3):

```bash
cd frontend && npx vitest run src/api.test.js src/pages/MyBookingsPage.test.jsx src/components/BookingRow.test.jsx
```

Before a U3 test file exists, pytest and Vitest report the missing files, which is the expected first Red.

The whole project check stays `make verify`. PostgreSQL: CI's `postgres` job runs `backend/scripts/pg_overlap_check.py`, which now includes the double-cancel round.

## Expected coverage targets

No coverage floor: the team set no coverage minimum. The target is one test per U3 rule or acceptance criterion (about 35, listed in the plan), and the existing suite stays green with no assertion changed.

## Mocking and stubbing

- Backend: real SQLite files, no database mocks. The clock is `api.now` (replaced in tests) and the `now` argument of `db.list_bookings_for` / `db.cancel_booking`, fixed at 2026-12-21 14:05. The race test uses real threads and a `threading.Barrier`.
- Frontend: `fetch` replaced with `vi.fn()` per test (200, 204, 403, 404, 409 and a rejected promise); the browser clock fixed with `vi.setSystemTime`; `sessionStorage` set per test.

## Test data

Rooms "Atlas" and "Boreal" and bookings for "Sam", "sam" and "Alex" created inside each test on 2026-12-21 and 2026-12-22; nothing is shared between tests.
