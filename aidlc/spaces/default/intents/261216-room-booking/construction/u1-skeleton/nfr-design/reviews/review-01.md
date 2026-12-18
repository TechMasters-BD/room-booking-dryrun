## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T10:41:31Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/reliability-design.md > Schema steps (last bullet) | The start-up race fix says the step transaction "takes a lock on `schema_version` first". On a fresh PostgreSQL database that table does not exist yet, so two API processes can both try to create it and one fails. The design also does not say how SQLite runs the steps in one transaction. Python's `sqlite3` module does not open a transaction before DDL by default, so a half-applied step 1 could be left behind. | State the bootstrap order: on PostgreSQL take `pg_advisory_xact_lock` (or create `schema_version` with `IF NOT EXISTS` inside the lock), then read the version. On SQLite open the connection in manual-transaction mode and use an explicit `BEGIN IMMEDIATE`. Add a test that a failing step leaves the version unchanged. | New |
| R-02 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/reliability-design.md > Schema steps (add-only, rollback) | Rollback is "redeploy the previous main", and the older build must run against a newer schema. Nothing says what start-up does when the stored `schema_version` is higher than the highest step the build knows. A naive "run steps above stored" is fine, but a strict equality check would refuse to start and break the rollback promise. | Say that a stored version above the build's last step is accepted with an INFO log line, and nothing is run. Add a test for it. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/reliability-design.md > Step 1 and Step 2 (reserved) | U2's step 2 can be added on both engines, so C2 holds. A SQLite trigger is fine as a step. A PostgreSQL exclusion constraint on `(room_id, tsrange(start_at, end_at))` needs the `btree_gist` extension. `CREATE EXTENSION` needs privileges, and Compose's default superuser has them. Step 1 gives no per-engine DDL for `id` (`INTEGER PRIMARY KEY AUTOINCREMENT` vs `GENERATED ... AS IDENTITY`). | Record in the design that step 2 on PostgreSQL may run `CREATE EXTENSION IF NOT EXISTS btree_gist`. Name the per-engine `id` DDL so steps are written once per engine. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/security-design.md > Name matching (Q3 = A) | `name_key` is trimmed and case-folded but not Unicode-normalised. "é" typed as one character and as "e" plus a combining accent are different keys, so a visually identical duplicate is accepted. The sort is by code point, not by locale. This is a small gap against BR1.3 and BR1.5, and the person's answers call for "case-folded" only. | Either add `unicodedata.normalize("NFC", ...)` before `casefold()` or record the limit as accepted. Say plainly that sorting is by code point. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > C2 shared-schema (rooms) | The design adds a `name_key` column and `schema_version` table that C2 does not list. They are additive and written only by U1, so U2, U3 and U4 are not affected. Still, C2 lists rooms as id, name, capacity and a reader of C2 will not expect the extra column. | Note `name_key` (written by U1 only) in C2, or state in `logical-components.md` that other units must not insert into `rooms`. Update BR1.2, BR1.5 and BR3.2 in the U1 functional design when the supersession is recorded. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/traceability.json > coverage | Coverage lists only NFR2.x, NFR3.1, NFR4.1 and NFR5.x. The Unit's own requirement IDs (S1.1 to S1.7, P1.x, O1.x, SC1.x) appear in the design files but not here. | Add rows for those IDs, or confirm that the upstream IDs listed are the full intended set. | New |
| R-07 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-design/security-design.md > Error handling | Validation is done by hand in the route, but a malformed (non-JSON) body is rejected before the route runs. Only "must be a JSON object" is specified. | State that a body that does not parse gets the same 422 "Request body must be a JSON object.". Add a test for it. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none listed for this stage | not run | Checked by reading the design files against the U1 functional design and contract C2 (no sibling-unit reads) |

### Summary

The design is sound and buildable with stdlib `sqlite3`, psycopg and plain SQL. Contract C2 holds (additive-only, U2 adds the overlap guard as step 2 on both engines). The two Major findings are small gaps the person should weigh before approving: how the first start-up serialises the schema steps on both engines, and what start-up does when the database schema is newer than the build.
