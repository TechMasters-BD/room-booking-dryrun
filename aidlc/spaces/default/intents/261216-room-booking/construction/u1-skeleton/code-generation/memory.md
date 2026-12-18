<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T10:55:00Z — Room input rules go in a small pure module `roombooker/rooms.py` so they are tested without the API; routes stay in api.py and SQL in db.py as the team layout says.
- 2026-12-18T10:55:00Z — psycopg sits in a `postgres` extra installed by the U5 deploy image; make setup stays SQLite-only, so the PostgreSQL path is first exercised in U5.
- 2026-12-18T10:55:00Z — make setup uses npm ci with a committed lockfile (Infrastructure Q2 = A) where the technical environment says npm install; the lockfile is made by the first install.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
