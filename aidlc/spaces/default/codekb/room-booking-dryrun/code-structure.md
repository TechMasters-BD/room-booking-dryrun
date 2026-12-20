# Code Structure: Room Booker

## Repository Layout

```
backend/
  pyproject.toml            package "roombooker"; extras dev (pytest, httpx, ruff), postgres (psycopg)
  Dockerfile, .dockerignore API image (deploy and CI only)
  roombooker/
    __init__.py
    api.py                  FastAPI app: every route under /api, error handlers, request log
    rooms.py                room rules (pure)
    bookings.py             booking, caller-name and id rules (pure)
    availability.py         day window, day slots, whole-number parsing (pure)
    db.py                   the only database module: schema steps, SQL, transactions
  scripts/
    smoke_check.py          deploy smoke check through nginx (httpx)
    watch_health.py         health poller and availability SLO report (httpx)
    pg_overlap_check.py     hand and CI check of the overlap guard on PostgreSQL
  tests/                    pytest, 14 modules + conftest.py
frontend/
  package.json, package-lock.json, vite.config.js, index.html
  Dockerfile, nginx.conf, .dockerignore   web image (deploy and CI only)
  src/
    main.jsx                entry: renders <App/> in StrictMode, imports styles.css
    App.jsx                 page switch, name state, history handling
    api.js                  the one fetch wrapper and endpoint helpers
    name.js                 sessionStorage name store
    times.js                date and time helpers (quarter hours, defaults, messages)
    styles.css              ALL styles (plain CSS)
    components/             TopBar, ApiBadge, NameGate, RoomForm, BookingForm, BookingRow,
                            DaySlots, RoomFinder (+ tests beside them)
    pages/                  RoomsPage, BookPage, MyBookingsPage, DayPage, FindPage (+ tests)
    test/                   setup.js (jest-dom, cleanup), fetchMock.js (stubFetch, jsonResponse)
docs/
  vision.md, technical-environment.md, deploy.md
  ui/                       README.md + mockups (book-a-room, rooms, my-bookings: .html + .png)
.github/workflows/ci.yml    CI
Makefile                    setup, backend, frontend, test, verify
docker-compose.yml          db, api, web services for the mob-laptop deploy
README.md                   (stale: describes the empty starting repo)
```

## File Classification

| Category | Files |
|---|---|
| Controller/Handler | `backend/roombooker/api.py` |
| Service/Use case (pure rules) | `backend/roombooker/rooms.py`, `bookings.py`, `availability.py` |
| Repository/DAO + Migration | `backend/roombooker/db.py` (schema `STEPS` 1-2 and all SQL) |
| Middleware | `log_request` middleware and exception handlers in `api.py` |
| Configuration | `pyproject.toml`, `package.json`, `vite.config.js`, `nginx.conf`, both `Dockerfile`s, `docker-compose.yml`, `Makefile`, `ci.yml` |
| UI shell | `frontend/src/main.jsx`, `App.jsx`, `components/TopBar.jsx`, `components/ApiBadge.jsx`, `components/NameGate.jsx` |
| UI pages | `frontend/src/pages/*.jsx` |
| UI components | `frontend/src/components/RoomForm.jsx`, `BookingForm.jsx`, `BookingRow.jsx`, `DaySlots.jsx`, `RoomFinder.jsx` |
| Utility/Helper | `frontend/src/api.js`, `name.js`, `times.js` |
| Static/Asset | `frontend/src/styles.css`, `frontend/index.html`, `docs/ui/*` (mockups, not app code) |
| Test | `backend/tests/*.py`, `frontend/src/**/*.test.js(x)`, `frontend/src/test/*` |
| Operations scripts | `backend/scripts/*.py` |

## Code Patterns

### Backend
- **Typed rule errors.** Each rule module raises its own `ValueError` subclass carrying `.message`: `RoomInputError`, `BookingInputError` / `BookingTimeError` / `RoomOutOfRange`, `CallerNameError`, `BookingIdInvalid`, `InputError`. `api.py` maps them to 400, 404 or 422 with `HTTPException(detail=...)`.
- **Database errors become domain exceptions** in `db.py`: `DuplicateRoomName`, `RoomNotFound`, `BookingOverlap`, `BookingNotFound`, `NotYourBooking`, `BookingStarted`. They are detected by SQLite message text or PostgreSQL SQLSTATE (23505, 23P01).
- **One SQL dialect switch.** SQL is written with `?` placeholders, and `db.sql()` swaps in `%s` for psycopg. `engine()` reads `DATABASE_URL`.
- **Blocking work off the event loop.** DB calls from async routes go through `run_in_threadpool`.
- **A replaceable clock.** `api.now()` is the clock, and tests swap it out.
- **Path and query values read as text**, so FastAPI never sends its own 422. The rules decide the message.

### Frontend
- **Function components with hooks.** No classes, no context, no state library.
- **One page at a time.** `App.jsx` decides the page from `PATHS` (`/`, `/book`, `/my-bookings`, `/day`, `/find`). `NEEDS_NAME` = book, myBookings, find puts `NameGate` in place of the page until a name exists.
- **Loading pattern.** `useEffect` runs one `getJson`, with an `active` flag guarding against setting state after unmount, and a `status` of `loading`, `loaded` or `error`.
- **Messages.** Success is `<p className="message message-success" role="status">`. An error is `<p className="message message-error" role="alert">` with a decorative `<span aria-hidden="true">! </span>`. Neutral text is `<p className="message">`.
- **Forms.** A `.field` wrapper holds `<label htmlFor>` and the control. Date and time pairs sit in `<fieldset className="date-time">` with a `<legend>`. Buttons show "...ing" text and are disabled while sending.
- **Accessibility.** The current nav link has `aria-current="page"`. `h1 tabIndex={-1}` receives focus after the name gate or a cancel. The inline cancel confirm moves focus to No and returns it on Escape or No. Table action headers use `.visually-hidden`.
- **Test hooks.** `data-testid` uses the kebab-case `{component}-{element}` convention on interactive elements.

### Styling (`frontend/src/styles.css`, 484 lines)
- **Box model.** Global `box-sizing: border-box`. `:root` tokens are `--text #1f2328`, `--muted #57606a`, `--border #d0d7de`, `--surface #f6f8fa`, `--accent #0b5cad`, `--success #116329` and `--error #a40e26`, with the font `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` and a white background.
- **Selectors are mostly classes,** plus a few id selectors for widths: `#room-name`, `#room-capacity`, `#booking-room`, `#day-room`, `#find-people`, `#name`. Element rules set the base for `button`, `h1`, `h2` and `:focus-visible` outlines.
- **Sections.** The file is split into commented sections: Top bar (M0), API badge, Page, Rooms table, Room form, Messages, Name in top bar, "Who are you?" (M1), Book form (M3), My bookings (M4), Day view (M5), Find a room (M6), visually-hidden, narrow screens.
- **Layout.** `.page` has `max-width: 48rem`, centred. The mockups use 1200px with 32px padding.
- **One breakpoint**, `@media (max-width: 767px)`. Forms stack, and the My bookings table becomes stacked cards (thead hidden, rows as blocks).
- **No inline styles, no CSS modules, no preprocessor, no external font.**
