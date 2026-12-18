# Code Summary — U3 `u3-my-bookings` (My bookings)

The developer built this from the approved `code-generation-plan.md`, Steps 1–13, writing each test first. Step 14 is these records.

## What was built

- **`GET /api/bookings/mine`:** the caller's bookings that have not ended, earliest start first (then id), joined to the room name, times as `YYYY-MM-DDTHH:MM:SS`; 400 without a name.
- **`DELETE /api/bookings/{booking_id}`:** one `DELETE … WHERE id = ? AND user_name = ? AND start_at > ? RETURNING id` in a write transaction; when nothing is deleted, a second read gives the reason. Answers 204, 403 "You can only cancel your own bookings.", 404 "Booking not found." (unknown, gone, or a bad id), 409 "This booking has already started.".
- **Id check:** 1–10 ASCII digits, value 1 … 2147483647, else 404 without a database call; FastAPI's 422 never appears.
- **U2 fix:** `POST /api/bookings` with `room_id` `0` or `2**70` now answers 404 "Room not found." (was 500 or 422).
- **My bookings page (M4):** loading, empty (link to Book), rows with Cancel or "In progress", inline "Cancel this booking?" with Yes and No, "Booking cancelled.", errors next to the row (409 turns the row "In progress"; 404 removes it). The name form appears first when no name is stored. A "My bookings" link was added to the top bar.
- **PostgreSQL check script:** adds 20 double-cancel rounds and a check of the list's time form.
- **`docs/deploy.md`:** one optional by-hand line to see the smoke booking under the name `smoke-check`.

## Files

- Backend changed: `bookings.py` (`booking_id`, `BookingIdInvalid`, `RoomOutOfRange`), `db.py` (`list_bookings_for`, `cancel_booking`, `BookingNotFound`, `NotYourBooking`, `BookingStarted`, `_time_out`), `api.py` (two routes, `_caller()` helper, `RoomOutOfRange` → 404), `scripts/pg_overlap_check.py`, `tests/test_booking_api.py` (2 new tests added at the end; nothing existing changed).
- Backend new tests: `test_my_bookings.py` (14), `test_my_bookings_db.py` (12), `test_my_bookings_api.py` (16).
- Frontend changed: `api.js` (`listMyBookings`, `cancelBooking`, errors carry `status`), `api.test.js` (4 new tests), `App.jsx`, `TopBar.jsx`, `styles.css`.
- Frontend new: `pages/MyBookingsPage.jsx` (+ 11 tests), `components/BookingRow.jsx` (+ 5 tests).

## Tests and checks

- `make verify` passes: ruff clean; pytest 160 passed (116 before + 44 new); Vitest 55 passed in 8 files (35 before + 20 new); vite build ok. The one pytest warning (Starlette's httpx notice) was already there.
- Red recorded for Steps 2, 4, 6, 9 and 10 before each Green (for example Step 6: `18 failed, 15 passed`, U3 routes 404 and the U2 fix `assert 422 == 404`).
- The 20-round double-cancel test passed 5 of 5 runs.
- **Hand timing (NFR1.9):** 50 rooms, 5,000 bookings, 400 calls each: list p95 9.7 ms (max 20.2), cancel p95 13.2 ms (max 17.5), against 200 ms.

## Not run here

- PostgreSQL: `pg_overlap_check.py` (with the new double-cancel round) has not run against PostgreSQL; none is available here. CI's `postgres` job is its first real run.

## Contract changes (for Build and Test)

- `DELETE /api/bookings/{booking_id}` adds **409** "This booking has already started." (a booking can be cancelled only before it starts; closes open question C1).
- A non-numeric or out-of-range `booking_id` answers **404**, not 422.
- `POST /api/bookings` with an out-of-range `room_id` answers **404**.
- `contract-summary.md` and `unit-of-work.md` were not edited from inside this unit.

## Deviations from the plan

1. `TopBar.jsx` changed (not in the plan's Touches list): the top bar had no My bookings link yet; added as mockup M0 says, with a test.
2. API errors in `api.js` carry `status` so the page can tell 404 from 409; messages unchanged.
3. `RoomOutOfRange` is raised after date parsing so a bad body still answers 422 before the room's 404, keeping U2's order.
4. `api.py` tidy: one `_caller()` helper for the name check; U2's behaviour and tests unchanged.
5. No index (`bookings_user_end`) and no schema change, by the person's choice; NFR1.10 is N/A, and the timing shows it is not needed at this size.
6. Focus handling and a "Cancelling..." label on Yes, per the interaction spec; rows stack on narrow screens.
