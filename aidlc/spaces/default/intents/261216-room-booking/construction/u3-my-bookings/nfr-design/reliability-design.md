# Reliability Design — U3 `u3-my-bookings`

Sources: `reliability-requirements.md`, `performance-requirements.md`, `security-requirements.md`, `scalability-requirements.md`, `observability-requirements.md`, `tech-stack-decisions.md` (U3 NFR Requirements) and its review (1 Major, 4 Minor); `functional-spec.md` (U3 Functional Design); `contract-summary.md`; U2's `db.py` as built (`STEPS`, `migrate()`, `write()`, `_time_value`, `_time_text`).

## R1 Schema step 3 — the list index (NFR1.10, NFR5.10; review Major)

`migrate()` runs only steps above the stored version, so the index is appended as step 3:

```python
SQLITE_STEP_3 = ["CREATE INDEX bookings_user_end ON bookings (user_name, end_at)"]
POSTGRESQL_STEP_3 = ["CREATE INDEX bookings_user_end ON bookings (user_name, end_at)"]
STEPS.append({SQLITE: SQLITE_STEP_3, POSTGRESQL: POSTGRESQL_STEP_3})
```

- A fresh start ends at version 3; a version-2 database upgrades to 3 and keeps its rows.
- An older (U2) build on a version-3 database logs U2's warning and runs (the index changes nothing it reads).
- The U1/U2 tests that read the version already expect `[len(db.STEPS)]`, so they need no change.

## R2 Cancel in one statement (S3.4, BR7.3–BR7.7; review Minor on PostgreSQL)

Inside `write()` on both databases:

```sql
DELETE FROM bookings WHERE id = ? AND user_name = ? AND start_at > ? RETURNING id
```

- One row back → cancelled (204).
- No row → in the same transaction `SELECT user_name, start_at FROM bookings WHERE id = ?` decides the reason: no row → `BookingNotFound` (404); other owner → `NotYourBooking` (403); started → `BookingStarted` (409).
- The delete itself checks owner and start, so two cancels racing on either database give one 204 and one 404, with no reliance on SQLite's `BEGIN IMMEDIATE` alone. The concurrency test runs on SQLite in `make verify`; on PostgreSQL in CI's `postgres` job (U5) by extending `pg_overlap_check.py` with a double-cancel round.

## R3 Times (NFR3.5)

- `now` comes from `api.now()` and is passed to `db.list_bookings_for(user, now)` and `db.cancel_booking(id, user, now)` as `_time_value(now)`, the same form U2 stores.
- Read times go through a new `_time_out(value)`: text on SQLite is returned as is; a `datetime` on PostgreSQL goes through `_time_text`. Both give `YYYY-MM-DDTHH:MM:SS`.
- Known limit (review Minor): local time has an ambiguous hour when clocks go back; the same as U2, accepted for one office.

## R4 Freed slot (NFR1.11)

Deleting the row is enough: the SQLite triggers and the PostgreSQL exclusion constraint only look at stored rows, so the slot can be booked again at once.

## R5 U2 fix (NFR1.12)

`bookings.read_booking` refuses `room_id` outside 1 … 2147483647 with `RoomOutOfRange` (a subclass of `BookingInputError`). In `api.create_booking` the `except RoomOutOfRange` clause comes before the generic `except BookingInputError` and answers 404 "Room not found.". A regression test sends `2**70` and `0`.

## R6 Page after a refusal (NFR1.13)

After a 409 the row switches to "In progress" with the API's detail and no Cancel; after a 404 the row is removed with the detail shown above the list; after a 403 the row stays with the detail.
