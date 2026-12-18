# Scalability Design — U4 `u4-availability`

Sources: `scalability-requirements.md` (NFR5.11, NFR5.12), `performance-design.md` (P1–P3), `contract-summary.md` (C2: schema changes additive only).

- **No schema step** (NFR5.11): `db.STEPS` is unchanged; the U1/U2 schema tests stay as they are.
- **Bounded answer** (NFR5.12): one room, one day, quarter-hour times (U2's `_on_quarter_hour`), so at most 96 slots. The finder answers at most the number of rooms (about 50).
- **Stateless**: both routes keep nothing between requests; one API process as today.
- **Growth path**: both queries already filter on `room_id` and `start_at`, which the U2 indexes (`bookings_room_start` on SQLite and the GiST exclusion index on PostgreSQL) serve. If the office grows past the stated size, the next step is to measure, then add an index only if timing needs it, as a new additive schema step. That index is not built now.
