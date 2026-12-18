<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2026-12-18T11:16:00Z — folded the functional-design review's findings in here: BEGIN IMMEDIATE + busy timeout (NFR1.7), 23P01 / trigger message → 409 only, strict calendar dates and fixed-width times (S2.3, NFR3.3), TZ for the clock (NFR3.2), index (room_id, start_at) on SQLite named as part of the guard (NFR1.2)

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
- 2026-12-18T11:25:00Z — review READY, 1 Major for NFR Design: a SQLite trigger does not check existing rows, so step 2 must pre-query for overlapping pairs and stop if any (NFR5.7); room check + insert in one BEGIN IMMEDIATE transaction with busy_timeout; write a PostgreSQL hand-check script for U5; DST edge hours accepted as local-time ambiguity
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
