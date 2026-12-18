<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2026-12-18T14:03:00Z — no questions: U3 reuses U2's clock, transaction and stack decisions; FD review minors folded in (ASCII-digit ids S3.3, U2 fix order NFR1.12, 409 row state NFR1.13, PG time form NFR3.5, 403/404 accepted S3.6)
- 2026-12-18T14:03:00Z — open: FD review Major — contract-summary.md and unit-of-work.md still list DELETE without 409/C1 answer; to be recorded in code-summary as a contract change for Build and Test

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
