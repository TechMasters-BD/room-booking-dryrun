<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T10:40:00Z — Room-name uniqueness is enforced by the database on the lowered, trimmed name (Q2 = A), so 409 never depends on a Python lookup.
- 2026-12-18T10:40:00Z — U1 adds a database check end_at > start_at on bookings now; the overlap guard stays with U2 (C2 ownership).

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T10:40:00Z — No separate frontend-components.md: U1 is a service unit, so the frontend component table lives in functional-spec.md.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-18T10:40:00Z — Different time column types per database (Q1 = A): keeps the PostgreSQL range guard simple in U2 at the cost of two DDL variants in db.py.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
