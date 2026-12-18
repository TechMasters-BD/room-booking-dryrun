<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2026-12-18T11:30:00Z — no questions asked: every choice was settled by the functional design and NFR answers or by the two reviews' findings (SQLite pre-check, BEGIN IMMEDIATE, 23P01 mapping, PG hand-check script)
- 2026-12-18T11:30:00Z — migrate() step lists may hold a Python function (for the SQLite pre-check); smallest change to U1's migrate

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
- 2026-12-18T11:28:00Z — review READY, 2 Major to settle in the U2 code plan: (1) async routes serialise on the event loop, so the concurrency test must call db.create_booking from two threads directly (and the booking route should be a plain def); (2) U1's migrate() refuses a newer stored version, which breaks team.md's rollback rule (older build runs on the current schema) once step 2 exists: propose logging a warning and running instead, since every step is additive. Minor: seconds must be 00 in the quarter-hour check; pg_overlap_check.py goes through db.py only; trigger SQL written in full
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
