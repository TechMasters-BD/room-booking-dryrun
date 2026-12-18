# Performance Test Results — Room Booker

Run on 2026-12-18 on the mob laptop, against the throwaway `roombooker-perf` copy (PostgreSQL 17.6), with 5 users at once and 400 calls per route. Times are in ms, measured from the laptop with httpx.

## Run 1: before the fix

The data was seeded in 43.8 s (500 rooms, 5,000 bookings).

| Route | p50 | p95 | p99 | max | 5xx | Result |
|---|---|---|---|---|---|---|
| `GET /api/health` | 10.6 | 18.4 | 24.3 | 35.5 | 0 | PASS |
| `GET /api/rooms` (500 rooms) | 65.8 | 98.1 | 121.9 | 146.1 | 0 | PASS |
| `GET /api/rooms/{id}/day` | 36.6 | 57.5 | 69.7 | 81.2 | 0 | PASS |
| `GET /api/rooms/available` | 59.4 | 89.6 | 108.3 | 111.7 | 0 | PASS |
| `GET /api/bookings/mine` | 46.2 | 75.7 | 96.5 | 115.3 | 0 | PASS |
| `POST /api/bookings` | 39.5 | 59.1 | 75.7 | 104.3 | 0 | PASS |
| `DELETE /api/bookings/{id}` | 35.0 | 51.9 | 62.0 | 90.9 | 0 | PASS |
| `POST /api/rooms` | 40.1 | 68.2 | 89.3 | 103.3 | 0 | PASS |
| **Clashing pairs** | | | | | **4** | **FAIL: 16 of 20 gave 201 + 409; 4 gave 201 + 500** |

## Defect found and fixed: clashing bookings deadlocked on PostgreSQL

- **What happened:** the API log showed `psycopg.errors.DeadlockDetected` (SQLSTATE 40P01). Two inserts for the same slot reached the exclusion constraint `bookings_no_overlap` together. Each waited for the other's transaction, and PostgreSQL cancelled one. `create_booking` only treated an exclusion violation (23P01) as an overlap, so the deadlock reached the user as a 500.
- **Impact:** **no overlap was ever stored**, so the data stayed correct. The losing person got a server error instead of "that slot is taken". This broke NFR1.4 ("every other request gets 409, never 500").
- **Why earlier checks missed it:** it depends on timing. `pg_overlap_check.py` passed its 20 rounds in CI and on the deploy, but on a fresh throwaway database it failed in round 0 (red, before the fix).
- **Fix, test first:**
  1. Red: a new check in `backend/scripts/pg_overlap_check.py` (`check_same_slot_bookings`) runs 50 rounds of 4 people booking the same slot. CI's `postgres` job runs it.
  2. Red: a unit test in `backend/tests/test_booking_db.py` (`test_postgresql_booking_locks_the_room_row_first`) runs in `make verify` without PostgreSQL.
  3. Green: in `backend/roombooker/db.py`, `create_booking` on PostgreSQL now looks up the room with `SELECT … FOR UPDATE` (`SELECT_ROOM_FOR_BOOKING`). Bookings for one room now wait in line, and the later one meets the constraint (409). The database constraint still decides; the lock only orders the inserts. SQLite is unchanged (`BEGIN IMMEDIATE` already queues writers).
- **After the fix:**
  - `pg_overlap_check.py` passed 3 times in a row on a throwaway PostgreSQL.
  - `make verify` passes: ruff clean, 247 pytest, 81 vitest, frontend build.

## Run 2: after the fix (fresh copy, image rebuilt)

The data was seeded in 59.6 s. The laptop was busy during this run (load average about 10), so every route, health included, was slower than in run 1.

| Route | p50 | p95 | p99 | max | 5xx | Result |
|---|---|---|---|---|---|---|
| `GET /api/health` | 12.0 | 20.0 | 28.8 | 51.6 | 0 | PASS |
| `GET /api/rooms` (500 rooms) | 84.9 | 193.6 | 295.4 | 371.0 | 0 | PASS (little headroom) |
| `GET /api/rooms/{id}/day` | 47.7 | 90.5 | 127.9 | 204.9 | 0 | PASS |
| `GET /api/rooms/available` | 75.4 | 117.8 | 146.8 | 220.1 | 0 | PASS |
| `GET /api/bookings/mine` | 56.3 | 93.9 | 121.7 | 137.6 | 0 | PASS |
| `POST /api/bookings` | 49.1 | 79.5 | 98.0 | 132.9 | 0 | PASS |
| `DELETE /api/bookings/{id}` | 42.5 | 62.2 | 72.8 | 92.0 | 0 | PASS |
| `POST /api/rooms` | 49.8 | 85.8 | 113.4 | 198.2 | 0 | PASS |
| **Clashing pairs** | | | | | **0** | **PASS: 20 of 20 gave 201 + 409** |

**Room list repeat:** two more runs of 400 calls with 5 users, now with **900 rooms**, on the same busy laptop: p95 177.7 and 168.8 ms, p99 203.4 and 223.8 ms, no 5xx.

## Bottleneck analysis

- **The slowest route is `GET /api/rooms`.** It returns every room with no paging (SC1.1, by design), so its time grows with the room count. At 500 rooms the p95 is 98 ms on a quiet laptop and about 194 ms on a busy one; at 900 rooms it is 169–178 ms. This is the first route that will break 200 ms.
- Writes are bounded by one transaction per request. The new room lock adds no measurable cost: `POST /api/bookings` p95 went 59 → 80 ms, in line with the busy laptop's general slowdown.
- Laptop load moves every number by 1.3–2×. The deploy shares the mob laptop, so the per-deploy latency spot check (A5) is the one to watch.

## Capacity notes

- The office shape (5 users, 500 rooms, 5,000 bookings) fits within every target.
- **When the room count passes about 500, or the A5 spot check on `GET /api/rooms` reaches 150 ms**, add paging to the room list. This is an additive change (SC1.3).
- Nothing to scale: one API process by design (SC1.2). The PostgreSQL defaults are enough at this size.

## Follow-up for the person

The fix is in the working tree, uncommitted. For it to reach the live deploy:
1. Commit it on `main`.
2. Push.
3. Wait for green CI (the `postgres` job now runs the same-slot check).
4. Redeploy with `docs/deploy.md`.

Until then, the live deploy can still answer 500 for a clashing booking, though no overlap can be stored.

## Sources

- `load-test-plan.md` (this folder)
- `construction/u2-book-a-room/nfr-requirements/performance-requirements.md` (NFR1.4)
- `construction/u1-skeleton/nfr-requirements/scalability-requirements.md` (SC1.1–SC1.3)
- `construction/*/nfr-design/performance-design.md`, `construction/*/nfr-design/scalability-design.md`
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/alarms.md` (A5)
- `performance-validation-questions.md`
