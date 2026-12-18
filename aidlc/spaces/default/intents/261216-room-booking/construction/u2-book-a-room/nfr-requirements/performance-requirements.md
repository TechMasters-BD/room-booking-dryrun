# Performance Requirements — U2 `u2-book-a-room`

Sources: `requirements.md` (NFR1, NFR3), U2 `functional-spec.md` (W2, W3) and `rules.md` (BR4.10, BR4.11), U1 performance target (200 ms p95, checked by hand), answers in `nfr-requirements-questions.md` (Q1 = A).

| ID | Requirement | Pass check |
|---|---|---|
| NFR1.1 | `POST /api/bookings` answers within 200 ms at the 95th percentile on the mob laptop with up to 50 rooms and 5,000 bookings, the same target as U1's routes | timed by hand with httpx at the U2 checkpoint, as in U1 |
| NFR1.2 | The overlap check uses the database guard only (no table scan in Python); the guard needs an index on room and time (the PostgreSQL exclusion constraint makes one; on SQLite the trigger's lookup uses an index on `bookings(room_id, start_at)` added in step 2) | the schema step creates it; pytest checks the index exists on SQLite |
| NFR1.3 | A refused overlap must not hold a write lock longer than the single insert attempt | covered by the 20-round concurrency test finishing in under 10 seconds |

No throughput target beyond a handful of people booking at once.
