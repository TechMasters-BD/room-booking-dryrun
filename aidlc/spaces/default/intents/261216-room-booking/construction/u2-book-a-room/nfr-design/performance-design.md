# Performance Design — U2 `u2-book-a-room`

Sources: U2 `performance-requirements.md` (NFR1.1–NFR1.3), `reliability-design.md` in this folder (step 2, booking insert), U1 `performance-design.md` (one connection per request, timing by hand).

- **NFR1.1**: `POST /api/bookings` is one short transaction: one room lookup by primary key and one insert. No list or scan in Python. Timed by hand at the U2 checkpoint with 50 rooms and 5,000 bookings, as U1 did.
- **NFR1.2**: the overlap lookup is done by the database guard only. SQLite's trigger query uses the step-2 index `bookings_room_start (room_id, start_at)`; PostgreSQL's exclusion constraint has its own GiST index. pytest checks the SQLite index exists.
- **NFR1.3**: the write lock is held only for the one-insert transaction (`BEGIN IMMEDIATE` → lookup → insert → commit or rollback). The 20-round concurrency test must finish in under 10 seconds; a longer run means a lock is held too long.

No caching: bookings must be read fresh.
