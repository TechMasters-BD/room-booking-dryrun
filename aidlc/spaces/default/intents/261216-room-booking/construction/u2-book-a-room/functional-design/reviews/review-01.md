## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T11:11:29Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/functional-design/functional-spec.md > W3 Two requests at the same moment (and rules.md > BR4.11) | W3 says "SQLite: writes are serialised; the second insert's trigger sees the first row". That holds only if the insert is the first statement of its transaction. The existing `db.connect()` opens a deferred `BEGIN`, and W2 step 5 checks the room (a read) before the insert. With SQLite's default rollback journal, two such transactions can both hold a read lock, and the second then fails to upgrade to a write with "database is locked". That surfaces as a 500, not the BR4.10 409, so AC2.3.4 (exactly one stored, the other 409) can fail on SQLite. | State how the SQLite insert is made safe: run the room check and the insert in one `BEGIN IMMEDIATE` transaction, or make the room check part of the insert statement. Also name which database error the API turns into 409 and which into 500. Add the two-thread test as a required test, not an optional one. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/functional-design/rules.md > BR4.11 and entities.md > Booking guard | The design says "the API maps the database refusal to the BR4.10 409" but does not say how the refusal is recognised. U1's `_is_unique_violation` shows the pattern is exact. PostgreSQL gives sqlstate 23P01 (exclusion violation). The SQLite triggers give a generic `IntegrityError` or abort, so they need a fixed, distinctive message to tell an overlap from other integrity errors (a foreign key, for example). The update trigger must also skip the row being updated (`id <> NEW.id`) and fire only on changes to `room_id`, `start_at` or `end_at`. | Specify in the spec: PG sqlstate 23P01, the SQLite trigger's `RAISE(ABORT, '<fixed text>')` and the match on it, the `id <> NEW.id` condition, and the touching-range form (`start_at < NEW.end_at AND NEW.start_at < end_at`). Also give the PostgreSQL range as `tsrange(start_at, end_at, '[)')` with `room_id WITH =`. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/functional-design/rules.md > BR4.8 | "Server's local clock" is used for the past check. The deploy runs the API in Docker, which defaults to UTC, while the page defaults to the browser's local time. Mixing the two can refuse a valid booking or accept one in the past by hours. | Name how the server's office time zone is set (for example a `TZ` setting in the Compose file) and add it to the tests as a fixed injected clock, as the test plan already does. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/functional-design/rules.md > BR4.3 | A well-formed but impossible date-time (for example `2026-02-30T10:00:00`) is not mentioned. Optional seconds are accepted by BR4.3 but must be `00` under BR4.5. The stored and returned text must be normalised to `YYYY-MM-DDTHH:MM:00`, because the SQLite text comparison depends on fixed width. | State that impossible dates give the BR4.3 start/end 422, and that times are stored in normalised fixed-width form. Add a test for a bad calendar date. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/functional-design/functional-spec.md > W4 Schema step 2 | `CREATE EXTENSION btree_gist` needs the database role to be allowed to create it (a trusted extension on PostgreSQL 13 or later, owner of the database). On the Compose PostgreSQL the default user is a superuser, so it works, but the spec does not say so. A failure here stops start-up, which is correct. The PostgreSQL path is also not exercised in `make verify`. | Add one line naming the PostgreSQL version and role assumption, and add a PostgreSQL smoke check of the exclusion constraint to U5's deploy checks. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none run | No validation tools are listed for this stage. All 14 AC2.x.y IDs in `traceability.json` resolve to stories.md; AC2.1.1 to AC2.3.5 each map to a BR4.x or BR5.x rule. No orphan rules. | Coverage is complete and the check order matches C1 and the requirements. |

### Summary

The design covers every AC2.x.y, keeps the check order and messages in line with C1, C2 and the requirements, and adds the overlap guard as additive schema step 2 with correct touching-range handling (half-open ranges). One Major gap remains: the SQLite concurrency claim depends on a transaction mode the current `db.connect()` does not give, so AC2.3.4 could end in a 500. The rest are Minor specification gaps.
