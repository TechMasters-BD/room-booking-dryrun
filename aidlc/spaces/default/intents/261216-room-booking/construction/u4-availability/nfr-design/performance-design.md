# Performance Design — U4 `u4-availability`

Sources: `performance-requirements.md` (NFR1.14–NFR1.16), `scalability-requirements.md`, `functional-spec.md` (W1, W2), `contract-summary.md` (C2 tables), `backend/roombooker/db.py` as built through U3 (`connect()`, `sql()`, `_time_value`, `_time_out`). No questions were needed.

## P1 — One statement per request (NFR1.16)

Day view: one query returns the room's existence and its bookings in the day together.

```text
SELECT r.id, b.start_at, b.end_at
FROM rooms r LEFT JOIN bookings b
  ON b.room_id = r.id AND b.start_at < :day_end AND b.end_at > :day_start
WHERE r.id = :room_id
ORDER BY b.start_at, b.id
```

No row → the room does not exist (404). One row with empty start → no bookings that day. One snapshot answers both questions, so there is no gap between the room check and the bookings read.

Room finder: one query.

```text
SELECT r.id, r.name, r.capacity FROM rooms r
WHERE r.capacity >= :people
  AND NOT EXISTS (SELECT 1 FROM bookings b
                  WHERE b.room_id = r.id AND b.start_at < :end AND b.end_at > :start)
ORDER BY r.name_key, r.id
```

Both are plain SQL constants in `db.py` with `?` placeholders converted by `sql()`; times are bound with `_time_value` and read back with `_time_out`.

## P2 — Slot building in Python (NFR1.14)

The clipped bookings (at most 96) become slots with one linear walk in a pure function; no sorting beyond the query's `ORDER BY`.

## P3 — No index, no cache (NFR1.14, NFR1.15)

No new index is added (the person's choice in U3, kept). Both queries filter on `room_id` and `start_at`, which the existing U2 indexes already serve: `bookings_room_start` on SQLite and the GiST exclusion index on PostgreSQL. At 50 rooms and 5,000 bookings, the worst case is one scan of the bookings table. Hand timing in Code Generation proves the 200 ms p95. No cache: answers must show bookings made a moment ago.

## Budget

| Step | Budget |
|---|---|
| Parse and check inputs | < 1 ms |
| One query | < 20 ms at 5,000 bookings |
| Build slots / rows, JSON | < 5 ms |
| p95 end to end (hand timing) | < 200 ms |
