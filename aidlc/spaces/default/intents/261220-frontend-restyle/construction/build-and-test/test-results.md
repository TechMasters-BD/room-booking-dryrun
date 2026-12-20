# Test Results: Frontend restyle

Run on 2026-12-20, in the workspace on `main` with the restyle uncommitted.

## Build

`make verify` exited 0.

- `ruff check .`: All checks passed!
- `vite build`: built in 111ms (`dist/assets/index-*.css` 8.14 kB, `index-*.js` 163.13 kB).

## Tests

| Suite | Command | Result |
|---|---|---|
| Backend (pytest) | `make verify`, step 2 | 247 passed, 0 failed, 0 skipped (1 deprecation warning from Starlette's test client, there before this work) |
| Frontend (Vitest, jsdom) | `make verify`, step 3 | 16 files, 94 passed, 0 failed (81 existing + 13 new) |
| Unit-scoped new tests | `cd frontend && npx vitest run src/components/TopBar.test.jsx src/pages/PageHeadings.test.jsx src/styles.test.js` | 3 files, 13 passed |

- **Before the change**: 13 files and 81 passed (the Code Generation baseline).
- **After**: nothing regressed.
- **Coverage**: no coverage tool is set up and the project has no coverage floor (team Testing Posture), so no coverage report.

## Unchanged-code checks

- `git diff --stat -- backend frontend/src/api.js frontend/src/name.js frontend/src/times.js` is empty: no API or rule change.
- `git diff --name-only` on existing `*.test.*` files is empty: no existing test or assertion was edited.
- The PostgreSQL checks (project rule: a throwaway PostgreSQL in Docker) were not run. No backend or database file changed, and they test only the backend booking guard.

## Browser check (real browser engine)

These ran in headless Google Chrome against `vite preview` of the production build. The API was a server already running on port 8000, used read-only: no data was written. Screenshots are in `screenshots/`.

| Check | Screenshot | Result |
|---|---|---|
| Rooms page at 1280px: header, pill navigation (Rooms current), badge, subtitle, dashed empty card, "Add a room" card with 44px inputs and a blue button | `rooms-desktop.png` | Matches the mockup; Inter loaded |
| Name page via `/book` at 1280px: Book pill current, card form, focus ring | `book-gate.png` | Matches the shared style |
| Narrow layout at 600px: header wraps, the badge moves to its own row, form fields stack, nothing overflows | `rooms-600.png` | No sideways scrolling |
| Width 375px requested | `rooms-narrow.png` | Inconclusive: headless Chrome would not lay the page out narrower than its minimum window width, so the shot shows a wider page cropped to 375px. The nav wraps (`flex-wrap`) and the fields stack, but 375px itself was not shown |
| Google Fonts blocked (`--host-resolver-rules`) | `rooms-no-inter.png` | System font shows and the layout is intact (NFR5) |

**Not seen in a browser** (needs a name and data, and the only API here was someone else's server, so nothing was written to it):

- the Book a room form;
- My bookings with rows and the cancel confirm;
- Room day slots;
- Find results;
- the red and green message boxes.

Their markup and texts are covered by the 94 jsdom tests; their look was not seen in a browser.

## Failures

None.
