## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T10:30:30Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/rules.md > BR1.3 and entities.md > Room.name | "Unique ignoring upper and lower case" is not defined for non-ASCII names. SQLite's built-in case folding (NOCASE or lower()) only covers ASCII. PostgreSQL lower() folds by locale. "Zoë" and "ZOË" could be refused on PostgreSQL but accepted on SQLite. The rule is also only tested on SQLite in U1. | State the intended scope (ASCII-only case folding, or Unicode) and one portable mechanism, for example a unique index on lower(name). Add a test line saying PostgreSQL behaviour is checked in U5. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/entities.md > Booking.room_id references Room.id; functional-spec.md > Test plan | C2 requires "room_id references rooms(id)". SQLite does not enforce foreign keys unless `PRAGMA foreign_keys=ON` is set on every connection. Neither the spec nor the test plan mentions this. The test plan covers the end ≤ start check but not the foreign key, so U2 could insert bookings for a missing room on SQLite. | Add a rule or W1 step that every SQLite connection enables foreign keys. Add a `db.py` test that a booking for a missing room_id is refused. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/rules.md > BR1.2 | Capacity has a lower bound but no upper bound. A huge integer (above 2^31 on PostgreSQL, or above 2^63 on SQLite) would pass BR1.2 and fail at the database as a 500. That breaks the error-shape and no-surprise intent of BR3.1. | Add an upper bound (for example 10000) to BR1.2 with the 422 message, and a test row. Or state that out-of-range values map to 422. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/rules.md > BR3.2; contract-summary.md > C2 open question | BR3.2 limits later units to "new tables, indexes, checks or triggers" and uses create-if-missing. U2's PostgreSQL guard will likely be an exclusion constraint on an existing table. That needs `ALTER TABLE ADD CONSTRAINT` and the btree_gist extension, which BR3.2 does not name. Create-if-missing alone will not add it to a database that already has the tables. | Add "constraints and extensions (additive)" to BR3.2. Note that U2 needs an idempotent upgrade step for existing databases. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/functional-spec.md > Test plan (BR1.2, BR3.1) | BR1.2 says `true`/`false` are not whole numbers, but the test plan lists only 0, -1, 2.5 and "8". The 500 handler in BR3.1 ("Something went wrong.") has no test. Unknown routes and methods (404 and 405) are not confirmed to use the `{"detail"}` shape. | Add test rows for capacity `true`, the unexpected-failure 500 body, and a 404 body. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/functional-design/functional-spec.md > header Sources and Checkpoint | The spec cites `mockups.md`, `interaction-spec.md` and `bolt-plan.md` B1. These were not in the review pass-list, so the M0/M2 wording and demo steps could not be checked. | Confirm those documents exist and match BR1.7 and BR2.2 wording. This is not blocking. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Stage validation tools | Not run | None were named in the dispatch brief. I checked cross-references by hand against the shared contracts. |
| Manual cross-check US1.1 (AC1.1.1 to AC1.1.4) | PASS | Covered by W3, BR1.1 to BR1.4 and BR1.7. |
| Manual cross-check US1.2 (AC1.2.1 to AC1.2.3) | PASS | Covered by W4, BR1.5, BR1.6 and BR1.7. The restart test is in the test plan. |
| Manual cross-check US5.1 (AC5.1.1 to AC5.1.3) | PASS | Covered by BR2.1 and BR2.2. |
| Manual cross-check C1/C2 | PASS | Routes, error shape, columns, the `user_name` to `user` mapping and ownership match. The `end_at > start_at` check is in U1. The no-overlap guard is left to U2. |
| Design-stage constraint | PASS | The spec has no implementation code. Only behaviour, rules and a diagram. |

### Summary

The U1 design covers every acceptance criterion of US1.1, US1.2 and US5.1. It matches contract C1 and C2 and leaves the no-overlap guard cleanly to U2 on both engines. It is implementable as a walking skeleton that passes `make verify`. The findings are small gaps in engine-specific behaviour (foreign keys, case folding, upper bounds) that can be settled during Code Generation.
