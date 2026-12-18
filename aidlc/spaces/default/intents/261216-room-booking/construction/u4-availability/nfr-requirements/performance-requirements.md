# Performance Requirements — U4 `u4-availability`

Sources: `functional-spec.md` and `rules.md` (U4 Functional Design: W1 day view, W2 room finder, BR9, BR10), `requirements.md` (NFR1–NFR5), `contract-summary.md` (C1 routes, C2 tables). No questions were needed: the targets follow the size and method already used for U2 and U3 (50 rooms, 5,000 bookings, hand timing with httpx).

| ID | Requirement | Pass / fail |
|---|---|---|
| NFR1.14 | `GET /api/rooms/{room_id}/day` answers within 200 ms at p95 on the mob laptop with 50 rooms and 5,000 bookings | Hand timing: 400 calls on a scratch SQLite file; p95 < 200 ms |
| NFR1.15 | `GET /api/rooms/available` answers within 200 ms at p95 with the same data | Same method; p95 < 200 ms |
| NFR1.16 | Each U4 request runs one SQL statement: the finder one query; the day view one query that returns the room's existence and its bookings together (for example the room LEFT JOIN its bookings in the day), so both come from one snapshot; no per-room or per-booking query | A test wraps the connection and counts exactly one executed statement per request |

Notes:
- No index is added (the person's U3 choice, kept for U4); the reads may scan `bookings`. The timing above is what proves that is fine at this size.
- The pages show "Loading the day..." / "Finding rooms..." while waiting; there is no client-side cache.
