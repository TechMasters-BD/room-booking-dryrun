# Code Quality Assessment: Room Booker

## Summary

The code base is small, consistent and well tested. Business-rule IDs are traced in comments throughout. The main debts are a stale root README and small duplications in the frontend. For the restyle intent, the binding constraint is the tests: much of the visible text and DOM structure is asserted.

## Tests

| Suite | Location | Size | Runner |
|---|---|---|---|
| Backend | `backend/tests/` (14 modules + `conftest.py`) | 153 test functions, 28 parametrisations | pytest; FastAPI `TestClient` over httpx; a fresh SQLite file per test |
| Frontend | `frontend/src/**/*.test.js(x)` beside the code, helpers in `src/test/` | 13 files, 81 cases | Vitest + jsdom + Testing Library; `stubFetch` replaces `fetch` |
| PostgreSQL guard | `backend/scripts/pg_overlap_check.py` | concurrency rounds | CI job against a postgres:17.6 service |

- **What is covered.** Backend: every endpoint, every rule and its order, the database guard (direct inserts, concurrent requests), migrations, logging privacy, the smoke check and the health poller. Frontend: every page and component, plus the `api.js`, `name.js` and `times.js` helpers.
- **What is not covered.** No coverage tooling is configured, which is the team's choice: there is no minimum. There are no end-to-end browser tests and no visual or CSS tests. The frontend tests query by role, label and text, so they guard behaviour and copy but not appearance.
- **Methodology.** TDD (team rule). An existing assertion must never be changed to make a test pass.

### What the tests lock for a restyle
See "Locked by tests" under each component in component-inventory.md. The structural locks are:
- table rows read through `getAllByRole("cell")`, so the first column must stay `<td>`;
- the Day and Find nav links;
- the badge in the banner;
- "Change" in the banner;
- the order of the Rooms empty-state text and the form.

## Linting and Formatting

- **Backend.** `ruff check`, configured in `backend/pyproject.toml` (E, F, I, B; line length 100; isort known-first-party `roombooker`). It runs first in `make verify` and in CI.
- **Frontend.** No linter and no formatter (team rule). Style is consistent by hand: double quotes, semicolons, 2-space indent, PascalCase components, camelCase functions.
- **Suppressions.** No TODO, FIXME, HACK, `# noqa` or `eslint-disable` anywhere in source, tests or scripts.

## CI/CD

- **`.github/workflows/ci.yml`.** Runs on every push and on manual dispatch, with `contents: read`. There are three parallel jobs:
  - `make verify`: Python 3.12 and Node 24 with an npm cache;
  - the PostgreSQL overlap check;
  - the env-file check and both Docker image builds.
- **No deploy from CI.** A person deploys by hand (`docs/deploy.md`). The deploy includes a backup, health checks, a smoke check, a time-zone check, the PostgreSQL guard check, a visual "API connected" check, and tags.

## Documentation

| Document | Quality |
|---|---|
| `docs/vision.md`, `docs/technical-environment.md` | Current; the source of truth for rules (`docs/ui/README.md` defers to them) |
| `docs/deploy.md` | Detailed runbook: deploy, recovery, data, watching, rollback, backup, password, network |
| `docs/ui/README.md` | Clear guide to the mockups, with a "where the documents win" table |
| Module docstrings and comments | Good; cite BR, US and NFR IDs and design decisions |
| Root `README.md` | **Stale**: still describes an empty greenfield repository and how to start the workshop |

## Code Quality Quick Assessment

| Criterion | Rating | Note |
|---|---|---|
| Naming clarity | good | descriptive names in both languages |
| Function size | good | small functions; `RoomFinder.jsx` (231 lines) and `db.py` (449 lines) are the largest, each single-purpose |
| Error handling | good | typed errors mapped at the API boundary; the frontend always shows `detail`; a 500 hides the cause and logs it |
| Test presence | good | every module has tests |
| Duplication | fair | `shownTime` exists in both `times.js` and `BookingRow.jsx`; the rooms-loading effect is repeated in three pages; the Start/End fieldset logic is repeated in BookingForm and RoomFinder |
| Dead code | good | none found |

## Technical Debt

1. **Stale root README.** `README.md` does not describe the app or how to run it.
2. **Duplicate helper.** `BookingRow.jsx` exports its own `shownTime`, identical to the one in `times.js`.
3. **Repeated loading effects.** RoomsPage, BookPage and DayPage share no hook.
4. **Full page reloads.** In-page `<a href>` links bypass `App.navigate`. They rely on the server's SPA fallback, and the name state survives only because of `sessionStorage`.
5. **Smoke check leftovers.** Each deploy's smoke check leaves a `smoke-...` room, because rooms cannot be removed. This is accepted.
6. **Styling outside the mockup palette.** `styles.css` uses a GitHub-like palette, a `system-ui` font and a 48rem layout. The restyle intent replaces this.

## Restyle Risks and Open Decisions

- **Inter font delivery.** None of these is in place yet:
  - (a) a `font-family` stack only (Inter shows only where it is installed);
  - (b) `@import` of Google Fonts in `styles.css`, which adds a third-party request from every browser;
  - (c) a self-hosted font file, which adds a file outside `styles.css` and needs a decision on licence and location.
  
  This needs a choice in Requirements Analysis.
- **The 409 message.** `docs/ui/README.md` asks for "<Room> is already booked <from> to <to>". The API and the tests use "That room is already booked at that time." This conflicts with "keep every API, rule and test as it is". The person must decide.
- **Mockup elements the tests rule out.** The always-visible "Booking as" input, the three-link nav, `<th scope="row">` cells and the form-above-table order on Rooms are all ruled out by existing tests and must be adapted in CSS rather than copied.
- **Contrast.** The mockup palette passes for body text (`#1A1A1A` and `#5F6368` on white or `#F7F7F5`). Pairs that are not in the mockups (the badge colours, disabled states) need checking when they are chosen.
- **Unverified env file.** The env template used by CI and the deploy was not opened in this scan, because a session permission rule denies `.env.*` reads. Its contents are unverified, but the restyle does not touch it.
