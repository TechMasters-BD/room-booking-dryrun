# Code Generation Plan: Frontend restyle to the docs/ui mockups

## Summary

- Builds: the mockup look (palette, Inter, header and pill navigation, cards, tables, message boxes, page headings) for every page, as plain CSS plus small markup additions
- Touches: `frontend/src/styles.css` (rewritten), `frontend/src/components/TopBar.jsx`, `frontend/src/pages/RoomsPage.jsx`, `BookPage.jsx`, `MyBookingsPage.jsx`, and new tests `frontend/src/components/TopBar.test.jsx`, `frontend/src/styles.test.js`, `frontend/src/pages/PageHeadings.test.jsx`
- Tests: 13 new Vitest unit tests (3 header, 3 page subtitles, 7 stylesheet rules); all 81 existing frontend cases and the backend suite stay unchanged and green

## Context

- Scope: express, zero-Unit, brownfield. Inputs: `inception/requirements-analysis/requirements.md` (FR1–FR9, NFR1–NFR5) and the code knowledge base `aidlc/spaces/default/codekb/room-booking-dryrun/` (especially `component-inventory.md`, which lists the text, roles and structure the tests lock).
- Methodology: TDD (team Testing Contract). For each behaviour: write the failing test, run it and record the failing output, then write the code that makes it pass, then run again.
- No backend file, no `api.js` / `name.js` / `times.js`, no existing test file, no `package.json`, `index.html`, `vite.config.js`, `nginx.conf` or Dockerfile changes (NFR2, NFR3). No new npm dependency.
- Markup changes are limited to Q3 = B. They cover the link order, a header inner wrapper, a decorative calendar icon, a "Booking as" label and page subtitles. No asserted text, label, role, `href` or `data-testid` changes or disappears.

## Blast radius

| File | Change | Dependents / tests | Impact |
|---|---|---|---|
| `frontend/src/styles.css` | Rewritten: new tokens, Inter `@import`, every component restyled | imported once by `main.jsx`; no test imports it today | medium (all pages look different; no behaviour) |
| `frontend/src/components/TopBar.jsx` | Link order; `.top-bar-inner` wrapper; `.app-brand` with an `aria-hidden` SVG; `.user-name-label` "Booking as" | `App.jsx`; banner assertions in `RoomsPage`, `NameGate`, `DayPage`, `FindPage` and `MyBookingsPage` tests (names, `href`s, `aria-current`, "Room Booker", "API connected", the name and Change) | low (all of those queries are by name/role, not by position) |
| `frontend/src/pages/RoomsPage.jsx`, `BookPage.jsx`, `MyBookingsPage.jsx` | One `<p className="page-subtitle">` after each `h1` | the page tests (no regex text queries exist, checked; subtitles reuse no tested string) | low |

## Steps

### Step 1: Project structure and configuration check
- [x] Confirm no structural change is needed. Vitest + jsdom + Testing Library are already set up in `frontend/vite.config.js` and `frontend/src/test/setup.js`, and no configuration file changes. (NFR3)

### Step 2: Test runner baseline
- [x] From the workspace root, run `cd frontend && npx vitest run` on the unchanged tree and record the baseline (expected: 13 files, 81 cases, all passing). This also confirms the unit-scoped command in `unit-test-instructions.md` runs. (NFR1, brownfield test baseline)

### Step 3: Header and navigation, Red (FR3.2, FR3.4, FR3.6)
- [x] Write `frontend/src/components/TopBar.test.jsx` with 3 tests that render `<TopBar>` directly:
  1. The Main navigation links read, in order, "Book", "Rooms", "My bookings", "Day", "Find", with `href`s `/book`, `/`, `/my-bookings`, `/day`, `/find`. (FR3.4)
  2. With `name="Ana"`, the banner shows the text "Booking as", then "Ana" and a "Change" button. With no name, "Booking as" is absent. (FR3.6)
  3. The banner contains an `svg` with `aria-hidden="true"`, and the brand still reads exactly "Room Booker". (FR3.2)
- [x] Run `cd frontend && npx vitest run src/components/TopBar.test.jsx` and record the failing output. Tests 1 and 2 must fail; test 3 fails on the missing svg.

### Step 4: Header and navigation, Green
- [x] In `frontend/src/components/TopBar.jsx`:
  - reorder `PAGES` to Book, Rooms, My bookings, Day, Find, keeping each `id`, `path` and `label`;
  - wrap the header content in `<div className="top-bar-inner">`;
  - put `<span className="app-brand">` around an inline calendar `<svg aria-hidden="true" focusable="false" className="app-icon">` (the mockup's path data) and the existing `<span className="app-name">Room Booker</span>`;
  - add `<span className="user-name-label">Booking as</span>` before `.user-name` inside `.user-name-area`.
  
  Keep every `className`, `data-testid`, `aria-*` and handler that exists today.
- [x] Run the TopBar test file again (green). Then run the full frontend suite to confirm the banner tests in the other files are still green.

### Step 5: Page headings, Red (FR4.2)
- [x] Write `frontend/src/pages/PageHeadings.test.jsx` with 3 tests, using `stubFetch` from `src/test/fetchMock.js` with the same routes the existing page tests use:
  - `RoomsPage` shows the subtitle "Every room in the office.";
  - `BookPage` shows "Pick a room, a day and a time.";
  - `MyBookingsPage` shows "The bookings you have made under your name.".
  
  Each subtitle has class `page-subtitle` and comes right after the `h1`. The mockup's "Rooms hold 2 to 20 people" and "group size" wording are not used, because they contradict the API rules and the scope.
- [x] Run `cd frontend && npx vitest run src/pages/PageHeadings.test.jsx` and record the failing output.

### Step 6: Page headings, Green
- [x] Add `<p className="page-subtitle">…</p>` directly after the `h1` in `RoomsPage.jsx`, `BookPage.jsx` and `MyBookingsPage.jsx`. Nothing else moves; the Rooms table stays before `RoomForm`.
- [x] Run the PageHeadings test file (green) and the full frontend suite (green).

### Step 7: Stylesheet rules, Red (FR1, FR2, FR3.3, FR6.1, FR7.1, FR9.1, NFR3)
- [x] Write `frontend/src/styles.test.js`. It reads `src/styles.css` as text with `node:fs` (`readFileSync(new URL("./styles.css", import.meta.url), "utf8")`) and has 7 tests:
  1. The first statement is `@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap");`. (FR2.1)
  2. The `:root` `font-family` starts with `"Inter"` and falls back to `system-ui`, then `sans-serif`. (FR2.2, NFR5)
  3. `:root` defines each palette value from FR1.1 under a named custom property: `--page`, `--card`, `--border`, `--text`, `--muted`, `--accent`, `--accent-tint`, `--error`, `--error-bg`, `--success` and `--success-bg`. (FR1.1)
  4. The `.top-nav-link[aria-current="page"]` rule sets `background: var(--accent-tint)`. (FR3.3)
  5. `.room-table` and `.booking-table` share a card rule with `border-radius: 12px` and `background: var(--card)`. (FR6.1)
  6. `.message-error` uses `var(--error-bg)` and `.message-success` uses `var(--success-bg)` as backgrounds. (FR7.1)
  7. The file contains `@media (max-width: 767px)`, no other `@import`, and no `!important`. (FR9.1, NFR3)
- [x] Run `cd frontend && npx vitest run src/styles.test.js` and record the failing output.

### Step 8: Stylesheet, Green (FR1–FR9)
- [x] Rewrite `frontend/src/styles.css` (keeping the plain-CSS-only header comment).
  - **Font and palette (FR1, FR2)**: the Inter `@import` first. Then the `:root` palette tokens from FR1.1 plus the mockup shades: input border `#D6D6D1`, label `#4A4F57`, table header `#FAFAF8`, row border `#EDEDE9`, current-link text `#1F338F`, alert border `#F2C9C6` and title `#8C1D18`, success border `#C4E3CF` and text `#174F2B`. The Inter-first font stack, and body background `var(--page)`.
  - **Header (FR3)**: a white `.top-bar` with a bottom border, and `.top-bar-inner` with max-width 1200px, margin auto, padding 12px 32px, flex, gap 32px and wrap. `.app-brand`: 17px, 700, gap 10px, with the accent icon. `.top-nav-link` pills: 10px 14px, radius 8px, `#4A4F57`, 500, 14px, a tint hover, and an accent focus outline. The current pill has the tint, `#1F338F` and 600. The badge is restyled and kept. `.user-name-label` is 13px muted. Change is an outlined secondary button.
  - **Page (FR4)**: `.page` has max-width 1200px, padding 40px 32px 56px, a flex column and gap 24px. `h1` is 30px, 700, -0.02em, with margin 0 and a visible focus outline kept. `.page-subtitle` is 15px muted with a -18px top gap so it sits 6px under the h1.
  - **Cards and forms (FR5)**: `.room-form-section`, `.booking-form`, `.day-form` and `.name-form` are white cards (1px border, radius 12px, padding 20px). `.field` labels are 13px, 500, `#4A4F57`. Inputs and selects are 44px high, radius 8px, `#D6D6D1`. Fieldsets are restyled. Primary buttons use the accent, 600 and radius 8px. `.secondary-button` and `.link-button` are outlined. Disabled buttons look disabled.
  - **Tables (FR6)**: `.room-table` and `.booking-table` are cards with `border-collapse: separate`, border-spacing 0, radius 12px and overflow clip. The `th` style is 12px uppercase muted on `#FAFAF8`, cells are 14px 20px, and there is no bottom border on the last row.
  - **Messages (FR7)**: `.message` is muted text. `.message-error` and `.message-success` are boxes with the FR7.1 colours, radius 10px and a CSS-only `::before` icon dot. The empty states are a dashed card for `.page > .message:not([role])`.
  - **Other pages (FR8.4)**: the Day slots and Find results are restyled as card lists, with "Free"/"Booked" kept in words.
  - **Narrow screens (FR9)**: `@media (max-width: 767px)` keeps today's stacking rules, sets page and header padding to 16px, and keeps the My bookings stacked rows.
  - **Contrast (NFR4)**: every text/background pair at or above 4.5:1. `#5F6368` on `#FFFFFF` is about 6.3:1, `#1F338F` on `#EEF1FC` about 10:1, white on `#2F4AD0` about 6.9:1, `#8C1D18` on `#FCEEEE` about 8.6:1, and `#174F2B` on `#EAF5EE` about 8.7:1.
- [x] Run the stylesheet test file (green), then the full frontend suite (green).

### Step 9: Refactor while green
- [x] Remove unused old tokens and duplicated rules from `styles.css`, keep the section comments, and confirm there are no inline `style` attributes in the `.jsx` files. Re-run the full frontend suite (green).

### Step 10: Build configuration check
- [x] Run `cd frontend && npx vite build` and confirm the build succeeds with the `@import` in place (NFR1).

### Step 11: Documentation and traceability
- [x] No project docs change. Record what was built, the decisions and the test results in `code-summary.md`, and the requirement coverage in `traceability.json`.

## Requirement coverage

| Requirement | Plan step(s) | Test |
|---|---|---|
| FR1.1, FR1.2 | 7, 8 | styles.test.js #3 |
| FR2.1, FR2.2 | 7, 8 | styles.test.js #1, #2 |
| FR3.1, FR3.3, FR3.5 | 4, 8 | styles.test.js #4; existing banner tests (badge) |
| FR3.2, FR3.4, FR3.6 | 3, 4 | TopBar.test.jsx #1–#3 |
| FR4.1, FR4.2 | 5, 6, 8 | PageHeadings.test.jsx |
| FR5.1–FR5.4 | 8 | visual check in Build and Test |
| FR6.1, FR6.2 | 8 | styles.test.js #5; existing table cell tests (FR6.2) |
| FR7.1, FR7.2, FR7.3 | 8 | styles.test.js #6; existing message text tests |
| FR8.1–FR8.4 | 6, 8 | existing page tests (DOM order, texts) |
| FR9.1 | 8 | styles.test.js #7 |
| NFR1 | 2, 9, 10 | full suite + build |
| NFR2, NFR3 | all | styles.test.js #7; diff shows no backend change |
| NFR4, NFR5 | 8 | contrast figures above; styles.test.js #2 |

## Testing Contract

```json
{
  "version": 1,
  "methodology": "tdd",
  "source": "team",
  "ordering": "For each behaviour, write a failing test before the code that makes it pass, then run it.",
  "scope": "express",
  "test_strategy": "minimal",
  "project_type": "brownfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "We write tests first for every behaviour, as part of every piece of work, never\nas a later clean-up.\n\n- **Methodology**: tdd\n- **Ordering**: For each behaviour, write a failing test before the code that makes it pass, then run it.\n- **Methodology evidence**: the team chose tests first in the interview (Q3, answer A), matching `docs/technical-environment.md` § Rules (\"Write the test first for every behaviour\").\n- **Coverage**: no coverage minimum for this workshop app; the existing suite stays green.\n- **Assertions are fixed**: never change an existing assertion to make a test pass (also a hard rule in `discovered-rules.md`).\n- **Tools**: pytest (with httpx) for the backend; Vitest and Testing Library for the frontend.\n- **One check for everything**: `make verify` (ruff, backend tests, frontend tests, frontend build) must pass before work lands on `main`.\n- **Booking rule**: the no-overlap rule is tested against the database itself (two overlapping inserts, the second refused), not only a Python pre-check."
    },
    {
      "layer": "project",
      "text": "- In Build and Test, run the PostgreSQL checks against a throwaway PostgreSQL started with Docker from the project's Compose file, under its own project name so the deploy's data volume is never touched; show each docker command before running it, then stop and remove the container and its volume. This is the one allowed use of Docker outside the deploy. (learned 2026-12-18)"
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "tdd",
    "runner_step": "Verify the existing test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Verify the existing test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - Red: write the failing tests and record the failing command output.",
      "Data model / database behavior - Green: implement only enough behavior to pass.",
      "Data model / database behavior - Refactor: improve the implementation while tests stay green.",
      "Repository / data access - Red: write the failing tests and record the failing command output.",
      "Repository / data access - Green: implement only enough behavior to pass.",
      "Repository / data access - Refactor: improve the implementation while tests stay green.",
      "Business logic - Red: write the failing tests and record the failing command output.",
      "Business logic - Green: implement only enough behavior to pass.",
      "Business logic - Refactor: improve the implementation while tests stay green.",
      "API / endpoint - Red: write the failing tests and record the failing command output.",
      "API / endpoint - Green: implement only enough behavior to pass.",
      "API / endpoint - Refactor: improve the implementation while tests stay green.",
      "Frontend behavior - Red: write the failing tests and record the failing command output.",
      "Frontend behavior - Green: implement only enough behavior to pass.",
      "Frontend behavior - Refactor: improve the implementation while tests stay green.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:fa132add3ce4ce4c994e193f2039edb5656e18cc5bcc8d54049229514197a221",
  "contract_sha256": "sha256:59dd5a0687c53bd09938426750e9fc97706eb74a182b74b74de55b5b96b597b0"
}
```
