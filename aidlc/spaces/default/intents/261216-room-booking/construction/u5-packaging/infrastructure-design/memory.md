<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

## Deviations

- 2026-12-18T12:56:00Z — images and CI use Python 3.12 and Node 24 (the documented floor in docs/technical-environment.md), not 3.14/26 as tech-stack-decisions.md said; answers NFR Design review Minor 4
- 2026-12-18T12:56:00Z — port 8080 bound to 127.0.0.1 by default (WEB_BIND overrides); answers review Minor 3
- 2026-12-18T12:56:00Z — time-zone check uses `docker compose exec api date` and a past-start booking in the smoke check, since no endpoint returns time (review Major 2); nginx resolver + variable proxy_pass for review Major 1
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
