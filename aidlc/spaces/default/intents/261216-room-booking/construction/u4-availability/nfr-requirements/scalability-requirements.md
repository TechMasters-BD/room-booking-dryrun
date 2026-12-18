# Scalability Requirements — U4 `u4-availability`

Sources: `functional-spec.md` (U4 Functional Design, notes for later stages), `requirements.md` (NFR5), `contract-summary.md` (C2 tables), U3's choice of no index (recorded in this intent's U3 Code Generation answers).

| ID | Requirement | Pass / fail |
|---|---|---|
| NFR5.11 | U4 is sized for one office: up to 50 rooms and 5,000 bookings, a handful of people at once; it adds no table, column or index | NFR1.14 and NFR1.15 timings at that size; `git diff` of `db.py` shows no new schema step |
| NFR5.12 | The day view returns at most one row per booking in the day plus one free row per gap; because U2 only stores quarter-hour times (`_on_quarter_hour` in `bookings.py`), every slot starts and ends on a quarter hour, so it lasts at least 15 minutes and a day has at most 96 rows in all, so the response stays small | Reasoning check in Code Generation; a test fills a day with 96 quarter-hour bookings and expects 96 booked rows and no free row |

If the office grows past this size, an index on `bookings (room_id, start_at)` is the first step; it is not built now.
