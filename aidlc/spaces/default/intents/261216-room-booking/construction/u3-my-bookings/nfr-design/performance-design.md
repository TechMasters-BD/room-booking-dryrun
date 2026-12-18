# Performance Design — U3 `u3-my-bookings`

Sources: `performance-requirements.md` (NFR1.9, NFR1.10) and `scalability-requirements.md` (U3 NFR Requirements); `reliability-design.md` in this folder (R1 index, R2 cancel); `functional-spec.md` (U3 Functional Design).

- **Index:** `bookings_user_end (user_name, end_at)` serves `WHERE user_name = ? AND end_at > ? ORDER BY start_at, id`; the few rows found are sorted in memory.
- **Cancel:** one `DELETE ... RETURNING` by primary key, plus one primary-key `SELECT` only when it refuses.
- **Check method (review Minor):**
  - `EXPLAIN QUERY PLAN` on SQLite in a test: the plan mentions `bookings_user_end`.
  - `EXPLAIN` on PostgreSQL read by hand once after the U5 deploy (a planner may pick a scan on a tiny table; recorded, not asserted).
  - Timing: the same method as U2 — a scratch SQLite file with 50 rooms and 5,000 bookings served by uvicorn, 400 calls of each endpoint with httpx, p95 under 200 ms; numbers go in `code-summary.md`.
