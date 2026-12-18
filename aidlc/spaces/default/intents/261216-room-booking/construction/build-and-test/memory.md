<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T15:20:00Z — frontend tests in jsdom counted as integration evidence; five page behaviours (P1.2, S2.6, S2.7, NFR1.13, S4.4) left Unverified for want of a real browser.
- 2026-12-18T15:20:00Z — NFR5.4's start-up case checked by hand here with a bad URL and an unwritable SQLite path (exit 3, one clear line); the unreachable-PostgreSQL case is the same code path.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T15:20:00Z — no loop-back to U5 Code Generation for the missing `.env.example` (S5.1): the write is blocked by this machine's permission rule, so a loop-back would hit the same block; put to the person instead.
- 2026-12-18T15:45:00Z — at the person's request, used Docker here for one throwaway PostgreSQL (Compose `db`, project `roombooker-pgcheck`, port 55432 because 5432 was taken; `DATABASE_URL` because the script does not read `TEST_DATABASE_URL`); all PostgreSQL checks passed; everything removed afterwards.
- 2026-12-18T15:35:00Z — after loop-back 1, S5.1 recorded Unverified, not Met: `.env.example` exists (the person made it), but its contents cannot be read here.
- 2026-12-18T15:22:00Z — Loop-back 1 to U5 Code Generation for `.env.example`, chosen by the person (Retry with fix).
- 2026-12-18T15:20:00Z — PostgreSQL and deploy targets left Unverified rather than started with Docker here: the team rule keeps Docker for the deploy only, and a person deploys.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
