# Developer Code Scan: room-booking-dryrun

Intent: `frontend-restyle` (express, Minimal depth). Snapshot commit `39cf6c46d46efdeb8b395129f26a2020a600d48a`, scanned 2026-12-20.

## Developer Code Scan Results

### Scan Coverage
- **Analyzed deeply**:
  - `frontend/src/` (every file: `main.jsx`, `App.jsx`, `api.js`, `name.js`, `times.js`, `styles.css`, `components/`, `pages/`, `test/`; the test files read in full or by every assertion line)
  - `frontend/package.json`, `frontend/vite.config.js`, `frontend/index.html`, `frontend/nginx.conf`, `frontend/Dockerfile`, `frontend/.dockerignore`
  - `docs/ui/README.md`, `docs/ui/book-a-room.html`, `docs/ui/rooms.html`, `docs/ui/my-bookings.html`
  - `docs/vision.md`, `docs/technical-environment.md`, `docs/deploy.md`, `README.md`
  - `backend/roombooker/` (`__init__.py`, `api.py`, `rooms.py`, `bookings.py`, `availability.py`, `db.py`)
  - `backend/pyproject.toml`, `backend/Dockerfile`, `backend/.dockerignore`
  - `backend/tests/` (`conftest.py` in full; every test function name and parametrisation in all 14 modules)
  - `backend/scripts/` (module docstrings, constants and contracts of `smoke_check.py`, `watch_health.py`, `pg_overlap_check.py`)
  - `Makefile`, `.github/workflows/ci.yml`, `docker-compose.yml`, `.gitignore` (the project's own lines), `.gitattributes`
- **Skimmed only**:
  - `docs/ui/*.png` (presence noted; the HTML mockups were read instead, since they carry the same screens)
  - `frontend/package-lock.json` (presence noted; versions taken from `package.json`, which pins exact versions)
  - `.env.example` (not opened: the session's permission rules deny reading `.env.*`; its role is known from `ci.yml`, `docker-compose.yml` and `docs/deploy.md`)
- **Left out**:
  - `frontend/node_modules/`
  - `frontend/dist/`
  - `backend/.venv/`
  - `backend/roombooker.egg-info/`
  - `backend/.pytest_cache/`, `backend/.ruff_cache/`, every `__pycache__/`
  - `backend/roombooker.db` (local SQLite data file, git-ignored by `*.db`)

### Packages Found
- `roombooker` (backend) - Python package / FastAPI service - Python 3.12 - the Room Booker HTTP API under `/api`, plus the only database module
- `roombooker-frontend` (frontend) - Vite + React single-page app - JavaScript (JSX) - the web pages: Rooms, Book, My bookings, Day, Find
- `backend/scripts/` - stand-alone operator scripts - Python - deploy smoke check, health poller with SLO report, PostgreSQL overlap check

### Build System
- **Type**: Make (top level) driving pip/setuptools (backend) and npm + Vite (frontend); Docker multi-image build for the deploy only
- **Config Files**: `Makefile`, `backend/pyproject.toml`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.js`, `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker-compose.yml`, `.github/workflows/ci.yml`
- **Build Dependencies**: frontend -> backend only over HTTP (`/api`, proxied by Vite in development and nginx in the deploy); no code-level dependency between the two packages. `backend/scripts/pg_overlap_check.py` -> `roombooker.db`, `roombooker.availability`. `make verify` = `ruff check` -> `pytest` -> `vitest run` -> `vite build`, stopping at the first failure.

### APIs Discovered
- REST (FastAPI) - `backend/roombooker/api.py` - 8 endpoints: `GET /api/health`, `GET /api/rooms`, `POST /api/rooms`, `GET /api/rooms/available`, `GET /api/rooms/{room_id}/day`, `POST /api/bookings`, `GET /api/bookings/mine`, `DELETE /api/bookings/{booking_id}`
- Frontend API client - `frontend/src/api.js` - 8 exported functions (`getJson`, `postJson`, `deleteJson`, `createBooking`, `listMyBookings`, `cancelBooking`, `getDay`, `findRooms`); every call sends `X-User` when a name is stored
- Browser storage contract - `frontend/src/name.js` - `sessionStorage` key `roombooker.name`
- Client-side routes - `frontend/src/App.jsx` - `/` (Rooms), `/book`, `/my-bookings`, `/day`, `/find`; nginx `try_files` serves `index.html` for them

### Frameworks & Libraries
- FastAPI - 0.168.3 - HTTP API
- uvicorn - 0.58.0 - ASGI server
- psycopg[binary] - 3.3.10 - PostgreSQL driver (optional `postgres` extra, deploy image only)
- sqlite3 - Python standard library - development database
- pytest - 9.2.0, httpx - 0.29.0, ruff - 0.17.8 - backend dev extras
- setuptools - 84.2.1 - backend build backend
- React / react-dom - 18.3.1 - UI
- Vite - 8.4.4, @vitejs/plugin-react - 6.3.1 - dev server and build
- Vitest - 5.1.2, jsdom - 31.3.0, @testing-library/react - 16.3.3, @testing-library/user-event - 14.6.15, @testing-library/jest-dom - 8.0.0 - frontend tests
- Runtime images: python:3.12-slim, node:24-slim (build stage), nginxinc/nginx-unprivileged:1.29-alpine, postgres:17.6

### Test Coverage
- **Test Directories**: `backend/tests/` (14 modules, 153 test functions, 28 parametrisations); `frontend/src/**/*.test.js(x)` co-located with the code (13 files, 81 `it` cases) with helpers in `frontend/src/test/` (`setup.js`, `fetchMock.js`)
- **Test Frameworks**: pytest with FastAPI `TestClient` (httpx); Vitest + Testing Library + jsdom
- **Coverage Config**: absent (team rule: no coverage minimum for this app)

### Code Quality Indicators
- **Linting**: `ruff check` with rules E, F, I, B and line length 100 in `backend/pyproject.toml`; no frontend linter and no formatter anywhere (team choice)
- **CI/CD**: `.github/workflows/ci.yml` on every push: `make verify`, a PostgreSQL 17.6 service job running `pg_overlap_check.py`, and a job that validates the Compose env file and builds both Docker images. No automatic deploy.
- **Documentation**: `docs/vision.md`, `docs/technical-environment.md`, `docs/deploy.md` are current and detailed; module docstrings and comments cite business-rule IDs (BR, US, NFR). Root `README.md` is stale (still describes an empty greenfield repository).

### Technical Debt Signals
- No TODO/FIXME/HACK, no `# noqa`, no `eslint-disable` found in source, tests or scripts.
- `shownTime` is defined twice: `frontend/src/times.js` and `frontend/src/components/BookingRow.jsx` (identical bodies).
- The rooms-loading effect (`getJson("/api/rooms")` with an `active` flag) is repeated in `RoomsPage.jsx`, `BookPage.jsx` and `DayPage.jsx`.
- In-page links (`<a href="/my-bookings">`, `<a href="/">`, `<a href="/book">` in BookingForm, RoomFinder, BookPage, DayPage, MyBookingsPage) do a full page load instead of `App.navigate`; works only because nginx/Vite fall back to `index.html`.
- `RoomFinder.jsx` (231 lines) holds four small sub-components plus the page logic; `db.py` (449 lines) is large but single-purpose.
- Root `README.md` is out of date with the code base.
- The smoke check leaves one `smoke-...` room per run because rooms cannot be deleted (accepted in `docs/deploy.md`).

## Handoff Summary
- **Intent-relevant finding**: All styling lives in one plain-CSS file, `frontend/src/styles.css` (484 lines, CSS variables at lines 9-21, one breakpoint at 767px), and every component uses class names only, with no inline styles. The restyle can therefore be done mainly in CSS. The markup the tests lock is what limits it. The mockups differ from the app in places the tests pin down:
  - **Navigation**: `TopBar.jsx` lines 3-9 hold five links (Rooms, Book, My bookings, Day, Find). The mockups show three (Book, Rooms, My bookings). `DayPage.test.jsx:173-177` and `FindPage.test.jsx` check that the Day and Find links exist in the banner, with `href` and `aria-current`, so those links must stay.
  - **API badge**: the "API connected" badge (`ApiBadge.jsx`) is in the banner, and `RoomsPage.test.jsx` "App top bar" checks for it there. It does not appear in the mockups. It is also the deploy smoke check (`docs/deploy.md` step 7), so it must stay.
  - **Name in the header**: the mockup's editable "Booking as" field is not built. The app has a name text plus a "Change" button (`TopBar.jsx` lines 38-52), and a full-page "Who are you?" form (`NameGate.jsx`). Both are asserted in `NameGate.test.jsx`.
  - **Row headers**: the mockup tables use `<th scope="row">` for the first column. The tests read `getAllByRole("cell")` (`RoomsPage.test.jsx:12`, `MyBookingsPage.test.jsx:40`, `BookingRow.test.jsx:29`), so the first column must stay `<td>`.
  - **My bookings columns**: these stay Room / Start / End, showing `YYYY-MM-DD HH:MM` text that the tests assert. The mockup shows Room+seats / Date / Time.
  - **Rooms page order**: the mockup puts the form above the table. The app shows the table first, and the empty-state text "No rooms yet. Add the first one below." is asserted.
  - **409 message**: `docs/ui/README.md` asks for the 409 message "<Room> is already booked <from> to <to>". The API sends `"That room is already booked at that time."` (`api.py:27`), and `BookPage.test.jsx:138-140` and `RoomFinder.test.jsx:163-165` assert that text. Changing it would change the API or a test, and the request says to keep both.
  - **Room size**: the mockup says rooms hold "2 to 20" people. The API rule is 1 to 1000 (`rooms.py:4-5`, DB CHECK).
  - **Inter font**: the mockups load Inter from Google Fonts with `<link>` tags. The app has no font asset and no external request today.
- **Risks / follow-up**:
  - **Inter source**: Requirements Analysis must decide how Inter is delivered. The options are a `font-family` stack only, an `@import` in `styles.css` (an external call to a third party), or a self-hosted font file (a new asset outside `styles.css`).
  - **409 message**: the conflict above must be settled with the person. The documents' table of where they win does not cover it.
  - **Text the tests read**: these must keep their text, roles and labels: `role="status"` / `role="alert"`, every label ("Your name", "Name", "Capacity", "Room", "Start date", "Start time", "End date", "End time", "People", "Date"), the button names, the link names and `href`s, and `data-testid`.
  - **Scope**: README's "Where the documents win" table applies. Quarter hours, at most 2 hours, no room removal, and no "Booked today" column. The People/timeline parts of the Book mockup are stretch features that already exist on the separate Find and Day pages. Restyle those pages in the same visual language, and do not move them into Book.
  - **Checks**: `make verify` must stay green. Root `README.md` also says a Claude Code hook blocks any edit that changes an existing test assertion. That hook is outside this scan and was not verified.
