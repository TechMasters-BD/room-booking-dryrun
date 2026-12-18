# Code Summary — U2 `u2-book-a-room` (Book a room)

The developer built this from the approved `code-generation-plan.md`, Steps 1–17, writing each test first. Step 18 is the records in this folder.

## Files

- **Backend, new:** `backend/roombooker/bookings.py` (pure rules: `caller_name`, `read_booking`, `check_times`, `CallerNameError`, `BookingInputError`, `BookingTimeError`), `backend/scripts/pg_overlap_check.py`, and tests `test_bookings.py`, `test_booking_db.py`, `test_booking_api.py`.
- **Backend, changed:**
  - `db.py`:
    - Schema step 2 for both databases.
    - `migrate()` now accepts a function inside a step, logs "schema upgraded to version N", and warns and carries on when the stored schema is newer.
    - New: `write()`, `create_booking()`, `room_exists()`, `RoomNotFound`, `BookingOverlap`, `_is_overlap()`.
    - Removed: `SchemaVersionError`.
  - `api.py`: `POST /api/bookings` and the `now()` clock function.
  - `tests/test_db.py`: three assertions changed, all decided by the person (see Deviations).
- **Frontend, new:** `src/name.js`, `src/components/NameGate.jsx`, `src/components/BookingForm.jsx`, `src/pages/BookPage.jsx`, and tests `name.test.js`, `NameGate.test.jsx`, `BookPage.test.jsx`.
- **Frontend, changed:** `api.js` (sends `X-User`; new `createBooking`), `api.test.js` (tests added), `TopBar.jsx` (Book link, the name, Change), `App.jsx`, `styles.css`.

## Key decisions

- **Overlap guard, SQLite** (schema step 2):
  - A pre-check stops the upgrade if bookings already overlap.
  - Index `bookings_room_start`.
  - Triggers `bookings_no_overlap_insert` and `bookings_no_overlap_update`. They refuse a row with `RAISE(ABORT, 'booking overlaps')`; the update trigger excludes the row itself.
- **Overlap guard, PostgreSQL** (schema step 2): extension `btree_gist` and the exclusion constraint `bookings_no_overlap` on the room and the `[start_at, end_at)` range.
- **Schema size:** no table or column was added.
- **Booking insert:** one `BEGIN IMMEDIATE` transaction looks up the room and inserts the booking.
- **409 or 500:** only PostgreSQL error code `23P01` or the SQLite trigger's message becomes 409 "That room is already booked at that time.". Every other database error is a 500.
- **Check order:**
  - The order is name (400), then body (422), then room (404), then time rules (422), then overlap (409).
  - An unknown room must answer 404 before any time rule is checked, so the time rules raise `BookingTimeError`. The API then checks `room_exists` and answers 404 or 422.
  - Only requests that break a time rule pay for the extra lookup.
- **Times:**
  - Parsed strictly, so impossible dates such as 30 February are refused.
  - Stored as `YYYY-MM-DDTHH:MM:SS`.
  - "Now" is the API machine's local time, read through `api.now()`, which tests replace.
- **Name form:** shown only before booking (the Book page) and when Change is pressed. The name is kept in `sessionStorage` under `roombooker.name` and sent as `X-User` on every call.

## Tests

- **`make verify` passes:** ruff is clean, pytest 104 passed, Vitest 35 passed, and the vite build succeeds.
  - pytest: 47 U1 tests and 57 new ones (26 rules, 16 database, 15 API).
  - Vitest: 16 U1 tests and 19 new ones.
  - I re-ran `make verify` myself after the build.
- **Concurrency:** the two 20-round tests (two threads calling the database directly, and two through the API) passed in 8 reruns. Every round had one success and one 409, never "database is locked" and never a 500.
- **Hand timing (NFR1.1):** 50 rooms, 5,000 bookings, 400 `POST /api/bookings` calls. Median 9.0 ms, p95 13.8 ms, maximum 19.1 ms, against the 200 ms target.
- **Red runs recorded:**

  | Step | Failure that came first |
  |---|---|
  | 2 | `SchemaVersionError` on version 99 |
  | 4 | `ImportError: bookings` |
  | 6 | 9 failures (`[1] == [2]`, `DID NOT RAISE IntegrityError`, no `SchemaStepError`) |
  | 8 | `create_booking`, `RoomNotFound` and `room_exists` missing; concurrency `round 0: []` |
  | 10 | `api` has no `now` |
  | 13 | `./name.js` not found |
  | 15 | `NameGate.jsx` and `BookPage.jsx` not found |

## Tests not executed in this stage

- **PostgreSQL step 2 and `backend/scripts/pg_overlap_check.py`:** there is no PostgreSQL server here. The script compiles and passes ruff. It is run by hand after the U5 deploy (decided in NFR Requirements, Q1 = A).

## Deviations from the plan

1. **Rollback (`rollback-questions.md`, Q1 = A):** U1 test 3 now expects a warning, not a refusal, when the stored schema is newer than the build.
2. **Schema-version checks (`build-questions.md`, Q1 = A):** U1 tests at lines 37 and 52 now expect `len(db.STEPS)` instead of `1`.
   - The project's assertion-protection hook blocked the developer's edit, and it could not be changed from inside the session.
   - The person made this edit themselves.
3. **Name form (`build-questions.md`, Q2 = A):** shown only before booking, not on every page.
4. **Check order:** `clean_booking` became `read_booking` plus `check_times`, and `db.room_exists` was added, so the order of answers matches `rules.md`.
5. **Build order:** the frontend Steps 13–16 were built before backend Steps 7–12 while those were blocked.
6. **Small UI choices:**
   - The success message shows the end date only when it differs from the start date.
   - The end time follows the start time until it is edited.
   - "Loading rooms..." replaces the whole form while rooms load.
   - Change is a button styled as a link.
   - The "My bookings" link goes to `/my-bookings`, which U3 builds.
7. **Extra tests:** a few beyond the plan's list, such as `room_exists`, times without seconds, a non-JSON body and an unreachable API.

## Hand-off to U5

- Pass the laptop's time zone to the API container as `TZ`.
- The API's database user must be allowed to create the `btree_gist` extension. The Compose superuser is.
- After deploying, run `cd backend && DATABASE_URL=postgresql://... .venv/bin/python scripts/pg_overlap_check.py` (with the `postgres` extra installed) and record PASS.
- Rollback now works across schema steps: an older build logs a warning and runs.
