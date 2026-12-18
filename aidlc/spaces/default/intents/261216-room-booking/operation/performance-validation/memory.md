<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
- 2026-12-18T17:55:00Z — Fixed the deadlock with a room row lock (`FOR UPDATE`) instead of retrying on 40P01. The lock orders the inserts so the constraint answers 23P01 (409), and adds no retry loop. Its cost is that bookings for one room queue; at office size that cost wasn't measurable.
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-18T17:35:00Z — Defect found: on PostgreSQL, 4 of 20 clashing booking pairs over HTTP got 500 (psycopg DeadlockDetected, 40P01) instead of 409. No overlap was stored. NFR1.4 says "never 500". pg_overlap_check passed its 20 rounds because the deadlock depends on timing. The person decides whether to fix it now or later.
