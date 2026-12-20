# Unit Test Instructions: Frontend restyle

## Framework and configuration

- Vitest 5.1.2 with jsdom 31.3.0, @testing-library/react 16.3.3, @testing-library/user-event 14.6.15 and @testing-library/jest-dom 8.0.0, already set up in `frontend/vite.config.js` (`test.environment: "jsdom"`, `setupFiles: ["./src/test/setup.js"]`). Nothing to install or configure.
- Network calls are stubbed with `stubFetch` and `jsonResponse` from `frontend/src/test/fetchMock.js`. `setup.js` unstubs globals after each test.

## Commands (run from the workspace root)

The unit-scoped command for this work's new tests runnable before the first Red step (Step 2 checks it):

```bash
cd frontend && npx vitest run src/components/TopBar.test.jsx src/pages/PageHeadings.test.jsx src/styles.test.js
```

Each test file on its own, for the Red and Green steps:

```bash
cd frontend && npx vitest run src/components/TopBar.test.jsx
```

```bash
cd frontend && npx vitest run src/pages/PageHeadings.test.jsx
```

```bash
cd frontend && npx vitest run src/styles.test.js
```

The existing frontend suite must stay green (no existing test or assertion is edited). Run it after each Green step:

```bash
cd frontend && npx vitest run
```

## Tests to write (Minimal strategy: one per requirement area, 13 total)

- `frontend/src/components/TopBar.test.jsx` (3): nav link order and `href`s (FR3.4); "Booking as" label with a name and its absence without one (FR3.6); a decorative `aria-hidden` svg and the brand text "Room Booker" (FR3.2). This also covers the happy-path floor for TopBar.
- `frontend/src/pages/PageHeadings.test.jsx` (3): the `.page-subtitle` text right after the `h1` on Rooms, Book a room and My bookings (FR4.2).
- `frontend/src/styles.test.js` (7): reads `src/styles.css` as text. It checks:
  - the Inter `@import` comes first (FR2.1);
  - the Inter-first font stack (FR2.2, NFR5);
  - the palette tokens (FR1.1);
  - the current-link tint (FR3.3);
  - the table card rule (FR6.1);
  - the message box backgrounds (FR7.1);
  - the 767px media query, no other `@import` and no `!important` (FR9.1, NFR3).

The tests cover the happy path and the edge cases the phase rules ask for: no name gives no label, the tests reject a stray `@import`, and the subtitles keep the tested DOM order.

## Mocking and test data

- TopBar is rendered directly with props (`currentPage`, `onNavigate`, `name`, `onChangeName`). `ApiBadge` inside it calls `GET /api/health`, so stub `"GET /api/health"` → `jsonResponse(200, {status: "ok"})`.
- Page tests stub the routes each page calls, as the existing page tests do: `GET /api/rooms` for Rooms and Book, and the my-bookings route for My bookings. Copy the exact route key from `MyBookingsPage.test.jsx`. Use the existing sample rooms (for example `{id: 1, name: "Atlas", capacity: 8}`).
- `styles.test.js` needs no mocks. It reads the file with `node:fs` (`readFileSync(new URL("./styles.css", import.meta.url), "utf8")`).

## Coverage targets

- There is no line-coverage floor for this project (team Testing Posture: "no coverage minimum for this workshop app; the existing suite stays green"), and no coverage tool is configured. Build and Test runs `make verify` on the full assembled suite. The visual requirements that no unit test can check (FR5, FR8, NFR4 contrast) are checked by eye there.
