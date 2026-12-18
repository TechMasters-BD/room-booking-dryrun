# Reliability Design — U4 `u4-availability`

Sources: `reliability-requirements.md` (NFR1.17, NFR2.6, NFR3.6, NFR3.7, NFR4.5, NFR5.13), `security-design.md` (D1), `performance-design.md` (P1), `functional-spec.md` (W1–W4, review notes), `backend/roombooker/db.py` and `backend/scripts/pg_overlap_check.py` as built through U3.

## R1 — Reads on the read path (NFR1.17)

`db.day_bookings(room_id, day_start, day_end)` and `db.free_rooms(people, start, end)` use `connect()`, like `list_rooms` and `list_bookings_for`, never `write()`. A booking made from the finder goes through `POST /api/bookings`; the database guard decides it, and a 409 is shown with the row removed (BR11.3).

## R2 — Errors (NFR2.6)

| Case | Answer |
|---|---|
| bad room id text | 404 "Room not found." (no database call) |
| missing or bad date | 422 "Date must be like 2026-12-21." |
| unknown room | 404 "Room not found." |
| missing or bad people | 422 "People must be a whole number of at least 1." |
| missing or bad start/end | 422 "Start and end must be date-times like 2026-12-21T10:15:00." |
| time rule broken | 422 with the U2 message, in U2 order |
| anything else | the U1 handler: 500 `{"detail": ...}`, logged once |

## R3 — Times (NFR3.6, NFR3.7)

- Day start = `datetime.combine(date, 00:00)`, day end = start + 1 day; naive local time, so every day is 24 hours of wall clock, also on clock-change days.
- Bound with `_time_value`, read back with `_time_out`, sent as `YYYY-MM-DDTHH:MM:SS`; the day end is the next day at `00:00:00`.
- Clipping: `max(start_at, day_start)`, `min(end_at, day_end)`.

## R4 — Pure slot function

`db.day_bookings` returns `None` for an unknown room, otherwise a list of `(start, end)` pairs as `datetime` values. It turns SQLite text into `datetime` with `datetime.fromisoformat`; PostgreSQL already gives `datetime`. `availability.day_slots(bookings, day_start, day_end)` takes those pairs in start order and returns slot dicts whose times are already text in the API form; tests cover AC4.1.1–AC4.1.3, touching bookings, a booking ending at 00:00, a full day of 96 quarter-hour bookings, and the DST dates 2027-03-28 and 2027-10-31.

## R5 — PostgreSQL check (NFR5.13)

`pg_overlap_check.py` gains: a booking 23:00 → 00:30 seen from the next day as booked 00:00–00:30 with times in the API form, and a finder search that touches an existing booking and still lists the room.

## R6 — One check (NFR4.5)

All new tests run in `make verify`; no existing assertion changes; the plan lists the U4 tests and the Red runs.

## R7 — Pages

A failed room list (Day view), day or search shows the API `detail` or "API not reachable" in the alert region; Show or Find stays usable for a retry by hand; nothing retries by itself.
