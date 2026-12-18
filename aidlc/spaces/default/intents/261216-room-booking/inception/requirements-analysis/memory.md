<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T07:04:00Z — Proposed endpoint paths (/api/rooms, /api/bookings, /api/bookings/mine) in requirements to make pass criteria testable; owner-only cancel, unique room names, capacity >= 1, no past bookings and midnight-crossing confirmed at the summary.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-18T07:04:00Z — Review flagged that the Book form (date + start + end) cannot express a booking ending the next day though FR2.3 allows midnight crossing; plus minor gaps (day-view clipping, clock source, name normalisation, cancel of past bookings, malformed datetimes, capacity upper bound).
