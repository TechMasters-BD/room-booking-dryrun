# Practices Discovery Evidence

> Lead: pipeline-deploy agent, working alone (collaborators off for the
> workshop scope, so there are no contribution files). Greenfield first run.

## What was inspected

| Source | What it gave |
|---|---|
| `aidlc/spaces/default/memory/org.md` (5 sections) | Framework defaults used as suggested answers: trunk-based on `main` with squash merges; integration branch `main`, changes by pull request; walking skeleton when the scope says `skeleton: on`; test-after with no coverage floor for `workshop`; deploy on merge to staging plus manual production approval; defer to project linter/formatter config. |
| `aidlc/spaces/default/memory/team.md` | All five sections empty: no affirmed baseline, so this is a first run, not a re-run. |
| `aidlc/spaces/default/memory/project.md` | Empty: no project-level practices. |
| `aidlc/spaces/default/intents/261216-room-booking/aidlc-state.md` | Greenfield, scope `workshop`, depth Minimal, test strategy Minimal, Construction Checkpoints enabled. |
| `.claude/scopes/aidlc-workshop.md` | `skeleton: on`, `testStrategy: Minimal`, collaborators off. |
| `docs/vision.md` | Product: Room Booker; staff book rooms, no double-booking under concurrency, simple web pages, `X-User` header instead of sign-in. No practice statements. |
| `docs/technical-environment.md` | Stack, layout, Makefile commands (`make verify` as the one check), walking-skeleton contents, test-first rule, deployment (Docker Compose on the mob laptop, GitHub Actions on every push), Rules and Prohibited tables. |
| `README.md` | Team works as a mob on one laptop; the repo holds requirements only. |
| Workspace (`git ls-files`, `git remote -v`) | No application code, no CI config, no linter/formatter config yet. One commit (`045f653`) on `main`; remote `origin` on GitHub. |
| `.claude/settings.json` | `git push` and `curl` denied for Claude; `make verify`, `make test`, `pytest`, `ruff check` pre-approved; hook `protect_test_assertions.py` on edits. |
| `.claude/hooks/protect_test_assertions.py` | Blocks any edit under `tests/` that removes or changes an existing `assert` line. |
| `practices-discovery-questions.md` | The completed interview: seven answers, the Consolidated Summary Confirmation ("Looks correct") and the Requested Changes Feedback. |

## Interview decisions

| Area | Question | Answer | Recorded as |
|---|---|---|---|
| Way of Working | Q1 | C: commit straight on `main` locally, a person pushes when ready | Integration branch `main`; changes reach `main` by direct push; one squash commit per piece of work; no long-lived branches. Replaces the org default (pull request). |
| Deployment | Q2 | A: a person deploys with Docker Compose after work lands and CI is green; roll back by redeploying the previous `main` commit, database changes additive | Manual deploy after green CI on the single mob-laptop environment. Replaces the org default (auto-deploy to staging, manual production gate), which does not fit a single-laptop setup. |
| Testing Posture | Q3 | A: tests first (TDD), no coverage minimum | `Methodology: tdd`; ordering "failing test first, then the code, then run it". Replaces the org default (test-after). |
| Walking Skeleton | Q4 + Requested Changes Feedback | X: the skeleton is unit U1 with the backend and frontend projects, the Makefile with `make verify`, the health route and badge, all database tables (rooms and bookings), the create and list rooms API and the Rooms page; `make verify` must pass at its checkpoint | Skeleton on, written in the person's words. This is wider than the draft (health route and badge only) and wider than the tech doc's first slice. |
| Code Style | Q5 | B: ruff check only, no formatters | `ruff check` blocks `make verify`; no `ruff format`, ESLint or Prettier. |
| User-facing text | Q6 | C: plain English strings for this workshop app | Not multilingual. A deliberate override, for this project only, of the person's general instruction that every app be multilingual from the first unit (language files, English default, CI failing on hard-coded strings). |
| Hard rules | Q7 | A, B, C, D | Six Mandated and six Forbidden rules in `discovered-rules.md`. |

The person confirmed the consolidated summary ("Looks correct"), and the
walking-skeleton answer was then changed through the Requested Changes
Feedback; the integrated artifacts follow the changed answer.

## Remaining uncertainty

- **Way of Working vs Construction worktrees**: the team commits straight on
  `main`. If Construction uses Bolt worktrees, each still lands on `main` as one
  squash commit, which matches this practice; no separate branch is pushed.
- **Skeleton size**: U1 now carries the rooms feature (tables, create and list
  rooms API, Rooms page), not just a health check. Units Generation and
  Delivery Planning should treat rooms as part of U1, so later units cover
  bookings.
- **Booking tables in U1**: the bookings table, with its no-overlap constraint,
  is created in U1 while the booking API comes later. How the constraint is
  tested in U1 (database-level test before any booking endpoint exists) is for
  Functional Design and Code Generation to settle.
- **Frontend lint**: no frontend linter was chosen; JavaScript style is
  unchecked by `make verify`.
- **CI not yet present**: the GitHub Actions workflow and Docker Compose files
  do not exist yet; they are created later (CI during Construction, the deploy
  in the Operation phase).
