<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2026-12-18T12:55:00Z — packaging unit writes only security-requirements and tech-stack-decisions (the stage's per-kind outputs); U2's hand-off (TZ, btree_gist, PostgreSQL check) folded in as NFR3.4, S5.5, NFR1.8
- 2026-12-18T12:55:00Z — open from U2's code review: a huge room_id (2**70) gives 500 instead of 404; belongs to U3/U2 code, not packaging

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
