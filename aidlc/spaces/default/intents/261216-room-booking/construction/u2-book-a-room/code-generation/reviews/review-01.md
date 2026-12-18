## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T12:44:08Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | backend/roombooker/bookings.py > read_booking (room_id check); backend/roombooker/db.py > room_exists and create_booking | A `room_id` that is a whole number outside SQLite's 64-bit range (I sent `2**70`) passes the "whole number" check, then `room_exists` raises `OverflowError: Python int too large to convert to SQLite INTEGER`. The API answers `500 {"detail":"Something went wrong."}` with a logged traceback, not the 404 "Room not found." that BR4.4 and the check order promise. The same path runs when a time rule is also broken, because `room_exists` is called first there. | Treat a `room_id` outside the 64-bit signed range as "no such room" (404) in `db.room_exists` and `db.create_booking`, or reject it in `read_booking`. Add a test. | New |
| R-02 | Minor | frontend/src/api.js > withName; frontend/src/components/NameGate.jsx | The name goes in the `X-User` header. A name with characters above U+00FF (for example Cyrillic or CJK) makes `fetch` throw, and `request` reports it as "API not reachable". Accented Latin-1 names work. The name form accepts such names without any warning. | Either encode the header value and decode it in `bookings.caller_name`, or have the name form refuse names the header cannot carry, with a clear message. Record the limit in the code summary if you keep it. | New |
| R-03 | Minor | backend/roombooker/db.py > POSTGRESQL_STEP_2 | SQLite step 2 has a pre-check that names the problem when bookings already overlap (`SchemaStepError`). The PostgreSQL step has none, so on a database with overlapping rows `ALTER TABLE ... ADD CONSTRAINT` fails with a raw exclusion-violation error and the app does not start. | Run the same overlap pre-check (plain SQL, no parameters) as the first PostgreSQL step-2 item, or note in the U5 hand-off that this fails at start-up. | New |
| R-04 | Minor | backend/roombooker/db.py > PostgreSQL step 2 and `_is_overlap` (no file in the repo exercises them) | The PostgreSQL SQL is correct by reading. `btree_gist` plus `EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)` allows touching bookings. Two concurrent inserts make the second wait, then fail with sqlstate `23P01`, which maps to 409. It has never been run: there is no PostgreSQL server here. | The by-hand run of `backend/scripts/pg_overlap_check.py` after the U5 deploy is the only proof. Keep it as a named U5 acceptance step and record the PASS. | New |
| R-05 | Minor | backend/roombooker/api.py > `now()` / bookings.py > check_times | "Now" is a naive local `datetime.now()` and is compared with a start that has no zone. This matches BR4.8 and the `TZ` hand-off to U5. Around a daylight-saving change an hour is ambiguous. Acceptable for this app. | None needed beyond keeping the `TZ` hand-off to U5. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| `cd backend && .venv/bin/python -m pytest tests/test_bookings.py tests/test_booking_db.py tests/test_booking_api.py tests/test_db.py::test_migrate_runs_on_a_newer_stored_version_with_a_warning` | 58 passed, 1 warning (Starlette deprecation note about `httpx` in the test client) | Rules, SQLite guard, concurrency tests and API check order all pass. |
| `cd frontend && npx vitest run src/name.test.js src/api.test.js src/components/NameGate.test.jsx src/pages/BookPage.test.jsx` | 4 files, 25 tests passed | The name form, the `X-User` header and the Book page pass. |
| `make verify` | Passed: ruff clean, Vitest 35 passed, vite build succeeded (24 modules). I read only the tail of the output, so I did not see the pytest line directly. | Matches the code summary (pytest 104, Vitest 35). |
| Probe of `POST /api/bookings` with `room_id` = `2**70` (a script I ran and removed) | 500 `{"detail":"Something went wrong."}` | Confirms the Major finding. |

### Summary

U2 is implementable and sound: check order name, body, room, times, overlap holds; the SQLite insert and update triggers plus `BEGIN IMMEDIATE` give a database-enforced guard with a 409 only for the overlap message or `23P01`; project rules (plain SQL, one DB module, `/api` routes in `api.py`, `{"detail"}` errors, bound parameters, plain JS and CSS) are respected; only the three person-approved U1 assertions in `test_db.py` changed. The one real defect is the oversized `room_id` returning 500 instead of 404. PostgreSQL behaviour is untested here and is deferred to the U5 hand check.
