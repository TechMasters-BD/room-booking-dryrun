<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T17:20:00Z — The person chose to have AI-DLC run the deploy commands (Q1 = B), with each command shown before it ran. They kept the team's "a person deploys" intent by pushing, creating `.env` and looking at the page themselves.
- 2026-12-18T17:20:00Z — The backup step needs the database running. On a redeploy after a rollback with `down`, the step `docker compose up -d --wait db` comes before `pg_dump`. `docs/deploy.md` assumes the stack is already up.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T17:20:00Z — Attempt 1 failed the smoke check because `TZ` in `.env` was UTC+6 while the laptop was on EST. It was rolled back at once with `docker compose down` and the volume was kept. Both clocks were recorded first, as evidence. The person fixed `.env`, and attempt 2 passed.
- 2026-12-18T17:20:00Z — One commit (`d1119de`) instead of one per unit, because the units share files that exist only in their final state. The person had allowed this fallback.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-18T17:20:00Z — `docs/deploy.md` step 1 doesn't say to start `db` before the backup when the stack is down. Worth a one-line fix in the runbook.
- 2026-12-18T17:20:00Z — The rollback to `deployed` (runbook §1) is still untried. Drill it on the next deploy.
