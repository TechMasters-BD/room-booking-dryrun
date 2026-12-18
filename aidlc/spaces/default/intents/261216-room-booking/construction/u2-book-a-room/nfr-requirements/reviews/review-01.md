## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T11:23:15Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/reliability-requirements.md > NFR5.7 | NFR5.7 says step 2 fails "for example when rows already overlap", with a pytest on SQLite using an overlapping pair. A SQLite trigger only checks future writes. Creating it does not look at existing rows, so with triggers alone step 2 succeeds on that database and the test cannot pass as written. Only the PostgreSQL exclusion constraint refuses existing overlaps when it is created. | State that step 2 on SQLite first runs an explicit overlap query over existing rows and stops with the clear log line (version stays 1) if it finds any. Or drop the SQLite half of the pass check. Name the choice in tech-stack-decisions.md. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/reliability-requirements.md > NFR1.7 and tech-stack-decisions.md > Transactions | NFR1.7 says a waiting writer "never" fails with "database is locked", but the wait is capped at 5 seconds, so "never" is only true under that cap. The text does not say how the 5-second wait is set (sqlite3 `timeout` or `PRAGMA busy_timeout`). The existing `db.py` already has a `BEGIN IMMEDIATE` helper and opens connections in autocommit mode, so the work is small. The booking path must use it for the room check and the insert together, which is what R-01 asked for. | Reword to "waits up to 5 seconds and then answers 500, never a silent loss". Name the mechanism. State that the room check and insert share one `BEGIN IMMEDIATE` transaction. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/performance-requirements.md > NFR1.3 | The pass check ("20-round test finishes in under 10 seconds") is only an indirect proxy for "refused overlap does not hold the lock longer than one insert". It also depends on the machine. | Make the target a measured one, for example a refused POST under concurrency answers within the NFR1.1 200 ms target, or say plainly that this is a smoke bound. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/traceability.json | The upstream NFR1 is concurrency safety, but NFR1.1 to NFR1.3 are latency and index targets filed under it. Only NFR1 to NFR5 are listed as upstream. The unit's own S2.1 to S2.7 and O2.1 to O2.4 are not in the coverage list at all, and NFR2 maps only to NFR2.3. | Use a separate ID prefix for the performance targets, or note they extend NFR1. Add S2.x and O2.x to coverage under the NFR2/NFR3 (and NFR4) lines they serve, or a note that they are unit-level. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/scalability-requirements.md > NFR1.4 and reliability-requirements.md > NFR1.6 | The upstream NFR1 requires the guard and the concurrent test on both engines. On PostgreSQL both are checked by hand in U5 only (accepted via Q1 = A, and consistent with team.md "Booking rule"). So the PostgreSQL half of the project's mandated rule has no automated check. | Keep as decided, but record in tech-stack-decisions.md an owner and a written hand-check script (two direct overlapping inserts, then the two-thread run) in U5. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u2-book-a-room/nfr-requirements/reliability-requirements.md > NFR3.2 | "Now" is local machine time, so in a zone with daylight saving a booking in the repeated or skipped hour is ambiguous. The text does not say this is accepted. | Add one line that DST edge hours are an accepted limitation of local-time storage. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none listed for this stage | not run | I traced the IDs by hand. NFR1 to NFR5 all resolve to requirements.md. C2 (U2 owns the guard, additive schema) is respected: step 2, no change to step 1. Project rules hold: no new library, plain SQL, database-enforced no-overlap, httpx unchanged. All the functional-design review findings (R-01 to R-05) are folded in. The earlier R-01 concern is covered by the NFR1.7 fix. |

### Summary

The targets are mostly measurable and testable, and the SQLite and PostgreSQL guard design is sound. The functional-design review findings are all folded in. The one real defect is NFR5.7: a SQLite trigger cannot detect existing overlapping rows, so that pass check needs an explicit pre-check. The rest is wording and traceability polish.
