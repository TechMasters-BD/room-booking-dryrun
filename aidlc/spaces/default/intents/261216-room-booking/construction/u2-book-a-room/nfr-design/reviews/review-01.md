## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T11:25:57Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/scalability-design.md > NFR1.4 (tests/test_concurrency.py) | The concurrency proof starts the app and books from two threads through HTTP. U1's routes are `async def` and call the synchronous `db` functions directly on the event loop (see `api.py` `create_room`). U2's `POST /api/bookings` reads the raw body, so it will be `async def` too. The two requests therefore run one after the other, and the test passes even with no `BEGIN IMMEDIATE` and no trigger. It cannot show that the guard works under a real race. | Add a database-level test: two threads call `db.create_booking` directly on separate connections, released by a `Barrier`, for 20 rounds. Expect exactly one success and one `BookingOverlap` per round. Keep the HTTP test only as a no-500 check. Or make the route a plain `def` so FastAPI runs it in a threadpool, and say so in the design. | New |
| R-02 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/reliability-design.md > Schema step 2 | Once step 2 is stored, a rollback to the previous `main` build fails to start. `migrate()` raises `SchemaVersionError` when the stored version is greater than `len(STEPS)`. `team.md` says rollback is "redeploy the previous main commit" and that "an older build still runs against the current schema". This is the first unit with a step 2, and the design does not mention the conflict. | State the rollback behaviour. Either relax the check so an older build starts on a newer, additive schema, or record that rollback needs a newer-compatible build and correct the `team.md` and U5 rollback text. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/reliability-design.md > Booking insert / PostgreSQL | The PostgreSQL guard is checked only by hand in U5. The U2 checkpoint (`make verify`) never exercises the exclusion constraint. `team.md` says the no-overlap rule is tested against the database itself, and the person chose this split. The one owner named is "whoever runs the U5 deploy". | Name the person who runs the check. Record in the design that the U2 checkpoint proves SQLite only, so nobody reads a green `make verify` as PostgreSQL proof. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/logical-components.md > PostgreSQL check | `backend/scripts/pg_overlap_check.py` runs "direct db calls". `team.md` and `project.md` say only `db.py` talks to the database. | Say the script calls only `db.migrate()` and `db.create_booking()`, and runs no SQL of its own. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/security-design.md > Body and time rules | The check list says "quarter hour" but does not say that seconds must be zero. `%H:%M:%S` accepts `10:15:30`. The SQLite trigger compares fixed-width text. A non-zero second would pass a loose check and be stored. | Say the quarter-hour check requires minute in {0,15,30,45} and second 0. Add a pytest case for `10:15:30`. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-design/reliability-design.md > Schema step 2, SQLite trigger | The SQLite trigger compares text. Nothing in the database requires the 19-character `start_at`/`end_at` format. The `CHECK` in step 1 compares text too. The format is guaranteed only by Python. This is acceptable, because `db.py` is the only writer, but it should be written down. The trigger form is correct: a `SELECT RAISE(ABORT, ...)` inside `BEFORE INSERT/UPDATE ... WHEN EXISTS(...)` surfaces as `sqlite3.IntegrityError` with the exact message. | Add one line recording that the text format is a `db.py` invariant. Spell out the trigger as `... WHEN EXISTS (SELECT 1 FROM bookings WHERE room_id = NEW.room_id AND start_at < NEW.end_at AND NEW.start_at < end_at [AND id <> NEW.id])` so the build does not guess. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| nfr-design stage validation tools | Not run; none were listed in the brief. | I checked cross-references by reading `traceability.json` against the design files and the built `db.py` and `api.py`. All 15 upstream IDs are covered; NFR5.1 is N/A with a reason. |

### Verified without findings

- **`BEGIN IMMEDIATE` and timeout**: `sqlite3.connect` uses its default 5-second busy timeout. The second writer waits for the lock, then the trigger sees the first row. Correct.
- **Touching ranges**: strict `<` on both sides in SQLite, and `[)` in PostgreSQL, both allow touching bookings.
- **PostgreSQL constraint**: `tsrange` over `timestamp without time zone` is immutable and valid for `EXCLUDE USING gist`. `btree_gist` is needed for `room_id WITH =`. `23P01` is the right sqlstate. DDL and `CREATE EXTENSION` inside the migration transaction are fine.
- **Update trigger**: excluding `id <> NEW.id` is correct, and the pre-check stops existing overlapping rows from slipping through.
- **Step 2 and `migrate()`**: the design appends to `STEPS` and leaves step 1 alone. Allowing a function in a statement list is a small change that fits the existing loop. The `?` replacement is not applied to these statements, and there are no `?` in the trigger SQL.
- **Error mapping**: 409 for overlap only. Other database errors go to U1's 500 handler. The room lookup and insert share one transaction.
- **Rules**: the design uses plain SQL, no ORM, database-enforced overlap on both engines, no new HTTP client, and `db.py` as the only database module.

### Summary

The guard design is sound on both engines, and the schema step fits the existing migrator. The two Major findings are a concurrency test that cannot actually race because the routes block the event loop, and a rollback path that the stored-version check would refuse. Both are cheap to fix at code generation. READY, with these for the human to weigh at the gate.
