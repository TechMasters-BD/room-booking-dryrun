<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T14:35:00Z — AC4.2.3 points to US2.2, which includes "no start in the past", so the finder refuses past starts with 422 (not asked; settled by the stories).
- 2026-12-18T14:35:00Z — a booking that ends exactly at the day start only touches the day and is not shown (BR9.4).

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T14:35:00Z — the day route reads room_id as text (404 for a bad id) although the contract types it integer, matching U3's id rule; noted as a contract change.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-18T14:35:00Z — touching bookings stay separate booked rows (Q1 = A): faithful to the data, one row per booking, at the cost of a slightly longer list.
- 2026-12-18T14:35:00Z — "Book this room" books straight away (Q2 = A); a 409 race is expected and handled by removing the row.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
