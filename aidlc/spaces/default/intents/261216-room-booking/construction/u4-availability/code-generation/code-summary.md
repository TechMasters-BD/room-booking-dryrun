# Code Summary — U4 `u4-availability` (Availability, stretch)

The developer built this from the approved `code-generation-plan.md`, Steps 1–12, writing each test first. Step 13 is these records.

## What was built

- **`GET /api/rooms/{room_id}/day?date=YYYY-MM-DD`** returns a room's slots for one day, 00:00 to the next 00:00.
  - Each booking in the day is clipped to the day and becomes its own `booked` row (Q1 = A).
  - `free` rows fill every gap.
  - No `X-User` is needed, and no names are returned.
  - A bad or unknown room id answers 404 "Room not found.". A missing or bad date answers 422 "Date must be like 2026-12-21.".
- **`GET /api/rooms/available?people=&start=&end=`** returns the rooms with capacity of at least `people` and no overlapping booking, ordered by name ignoring case, then id.
  - Touching bookings do not count as overlapping.
  - A bad `people` answers 422 "People must be a whole number of at least 1.". Times that break any booking rule answer 422 with the same message as `POST /api/bookings`.
  - It is declared before the day route.
- **Day view page (`/day`, M5)** opens without a name. It has a room select, a date, and a Show button. It handles the following states:
  - "Loading the day..."
  - "Free all day (00:00 - 24:00)"
  - "No rooms yet."
  - errors shown as the API `detail` or "API not reachable"
- **Find a room page (`/find`, M6)** asks for the name first (Q3 = A). It takes People plus start and end, and lists each room as name, "N seats" and "Book this room".
  - "Book this room" books straight away (Q2 = A).
  - 201 shows "Booked …" and removes the row. 409 shows "That room is already booked at that time." and removes the row. Any other error shows its `detail` and keeps the row.
- **Top bar** gains "Day" and "Find".
- **PostgreSQL check script** gains a day-view clipping check and a finder touching-booking check.

## Files

- Backend:
  - New `availability.py`: `day_window`, `whole_number`, `day_slots`.
  - `bookings.py`: `_parse_date_time` renamed to public `parse_date_time`, with the same behaviour.
  - `db.py`: `day_bookings` (one LEFT JOIN query) and `free_rooms` (one `NOT EXISTS` query), both on `connect()`; `_time_in` turns SQLite text into `datetime`.
  - `api.py`: the two routes, with every parameter read as raw text.
  - `scripts/pg_overlap_check.py`: the two new checks.
- Backend tests: `test_availability.py` (30), `test_availability_db.py` (10), `test_availability_api.py` (33), counted with parametrised cases.
- Frontend:
  - New `times.js`: time helpers moved from `BookingForm.jsx` with no behaviour change, plus `apiTime`.
  - `api.js`: `getDay`, `findRooms`.
  - `App.jsx`, `TopBar.jsx`, `BookingForm.jsx` and `styles.css` changed.
  - New `DayPage.jsx`, `DaySlots.jsx`, `FindPage.jsx`, `RoomFinder.jsx`.
- Frontend tests: api 3, times 4, DaySlots 3, DayPage 7, RoomFinder 7, FindPage 2.

## Tests and checks

- `make verify` passes:
  - ruff is clean.
  - pytest: 233 passed (160 before + 73 new).
  - Vitest: 81 passed (55 before + 26 new).
  - vite build is OK.
  - The one pytest warning (Starlette's httpx deprecation notice) was there before U4.
- Red results were recorded for Steps 2, 4, 6, 9 and 10 before each Green. For example, Step 6 had 33 failures because the routes did not exist yet.
- No existing test or assertion was changed. Two of the developer's own new tests were corrected before Green: overlapping setup data was split into two tests, and `zip` became `pairwise` to satisfy ruff.
- **Hand timing** (NFR1.14, NFR1.15), with 50 rooms, 5,000 bookings and 400 calls per route; both are far under the 200 ms target:

  | Route | p50 | p95 | max |
  |---|---|---|---|
  | Day view | 3.5 ms | 4.9 ms | 8.1 ms |
  | Finder | 4.2 ms | 5.7 ms | 11.2 ms |

## Not run here

- PostgreSQL: the two new checks in `pg_overlap_check.py` have not run against PostgreSQL. They were exercised once against a scratch SQLite file, which was then deleted. CI's `postgres` job is their first real run.

## Contract notes (for Build and Test)

- `GET /api/rooms/{room_id}/day` reads `room_id` as text. A non-numeric or out-of-range id answers **404**, not 422. `contract-summary.md` still types it as an integer and was not edited from inside this unit.
- `GET /api/rooms/available` is declared before the day route, as the contract asks. The two paths cannot clash in any case, because they have different numbers of segments.

## Deviations and choices

1. The Find page loads no room list (M6 has no room select). A failed room list applies only to the Day view, where it shows the error and keeps Show disabled.
2. The People field starts empty and is not `required`, so the API's 422 message is what the person sees.
3. With a group of one, the empty-result text reads "1 people".
4. Each "Book this room" button is described by its room name (`aria-describedby`).
5. No index and no schema change; the existing U2 indexes serve both queries.
