<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2026-12-18T11:20:00Z — rule IDs continue from U1 (BR4.x API, BR5.x page) so they never collide with U1's BR1–BR3; check order 400 → 422 body → 404 → 422 time → 409 set here because C1 lists the codes but not their order
- 2026-12-18T11:20:00Z — no Python overlap pre-check: the database guard is the only overlap check, so the API and database can never disagree (project Mandated rule)

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

- 2026-12-18T11:20:00Z — PostgreSQL exclusion constraint needs btree_gist (CREATE EXTENSION rights); fine for the Compose superuser, and the PostgreSQL concurrency test can only run where a PostgreSQL exists (U5)

## Open questions
- 2026-12-18T11:13:00Z — review (READY, 1 Major): SQLite deferred BEGIN can give "database is locked" (500) instead of 409 under concurrency; carry into NFR Design: BEGIN IMMEDIATE for the booking insert, map 23P01 / the trigger's fixed message to 409, update trigger needs id <> NEW.id, name the server time zone (TZ) for BR4.8, reject impossible dates and normalise times to fixed width
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
