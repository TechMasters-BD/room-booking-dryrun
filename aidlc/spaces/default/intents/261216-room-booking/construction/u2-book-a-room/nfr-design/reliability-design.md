# Reliability Design — U2 `u2-book-a-room`

Sources: U2 `reliability-requirements.md` (NFR1.6, NFR1.7, NFR5.6, NFR5.7, NFR3.2, NFR3.3, NFR4.2), `scalability-requirements.md` (NFR1.4, NFR1.5), `tech-stack-decisions.md`, `functional-spec.md` (W3, W4), `contract-summary.md` (C2), the built U1 `backend/roombooker/db.py` (`STEPS`, `migrate()`, `_transaction()`), the reviews of U2's functional design and NFR requirements.

## Schema step 2 (NFR5.6, NFR5.7, NFR1.6)

`STEPS` gets a second entry; step 1 is not touched. `migrate()` already runs every step above the stored version in one transaction under `BEGIN IMMEDIATE` (SQLite) or the advisory lock (PostgreSQL), and stores the new version only when all statements succeed.

| Engine | Step 2 statements |
|---|---|
| SQLite | (1) pre-check: find any two bookings of the same room that overlap; if one exists, raise `SchemaStepError("Step 2: bookings already overlap; fix them before upgrading.")` — needed because a new trigger does not look at rows already stored (NFR review finding). (2) `CREATE INDEX bookings_room_start ON bookings (room_id, start_at)`. (3) `CREATE TRIGGER bookings_no_overlap_insert BEFORE INSERT ON bookings` that runs `SELECT RAISE(ABORT, 'booking overlaps')` when a row with the same `room_id` has `start_at < NEW.end_at AND NEW.start_at < end_at`. (4) The same as a `BEFORE UPDATE` trigger, which also requires `id <> NEW.id`. |
| PostgreSQL | (1) `CREATE EXTENSION IF NOT EXISTS btree_gist`. (2) `ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)`. PostgreSQL itself refuses to add it when rows already overlap, and refuses the extension without the right; either error stops the start (NFR5.7). |

To carry the SQLite pre-check, a step's statement list may hold a Python function as well as SQL text; `migrate()` calls a function with the open connection and runs a string as SQL. This is the only change to `migrate()`.

The `'[)'` range and the strict `<` comparisons both treat touching bookings (one ends 11:00, the next starts 11:00) as not overlapping.

## Booking insert (NFR1.4, NFR1.7)

- `db.create_booking(room_id, user_name, start_at, end_at)` opens its own transaction with `BEGIN IMMEDIATE` on SQLite (a new `write()` helper beside `connect()`), so it holds the write lock before it reads. Python's `sqlite3` waits up to its default 5-second timeout for that lock; with one-insert transactions the wait is milliseconds.
- In that one transaction: read the room's name (no row → `RoomNotFound`), insert the booking with `RETURNING id`, and return the booking with `room_name`. The room check and the insert share the transaction, so a room cannot disappear between them.
- PostgreSQL uses the default READ COMMITTED; the exclusion constraint makes the second of two concurrent inserts wait for the first and then fail.
- The overlap refusal is recognised in one function, `_is_overlap(error)`: PostgreSQL sqlstate `23P01`, or SQLite `IntegrityError` whose message is exactly `booking overlaps`. It becomes `BookingOverlap`, which the API answers with 409. Every other database error goes to U1's 500 handler.

## Times and the clock (NFR3.2, NFR3.3)

- Request times are parsed with `datetime.strptime` against `%Y-%m-%dT%H:%M:%S` and `%Y-%m-%dT%H:%M`, so `2026-02-30T10:00:00` is refused (422), and stored with `isoformat(timespec="seconds")`, always 19 characters.
- On PostgreSQL the parsed `datetime` is passed as a parameter; on SQLite its fixed-width text. Reads format both back to the same text.
- `now` is a function argument of the time-rules check, `datetime.now()` (local, naive) by default. U5's Compose file passes the laptop's `TZ` to the API container. Daylight-saving edge hours (the repeated or skipped local hour) are accepted as the ambiguity of local time; no special handling.

## Verification

- pytest (SQLite, in `make verify`): version-1 file upgrades to 2; second start harmless; overlapping pair blocks the upgrade with the message and leaves version 1; direct overlapping insert and update refused; touching and other-room accepted; index exists; 20-round two-thread test leaves exactly one booking each round, no 500.
- PostgreSQL (U5, by hand): `backend/scripts/pg_overlap_check.py` (written in U2's code, run in U5) applies the schema to an empty database named by `DATABASE_URL`, then runs the direct-insert and the 20-round concurrency checks and prints PASS or FAIL. Owner: whoever runs the U5 deploy.
- `make verify` passes at the U2 checkpoint (NFR4.2).
