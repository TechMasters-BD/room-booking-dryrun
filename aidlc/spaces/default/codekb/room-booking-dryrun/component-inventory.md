# Component Inventory: Room Booker

Each heading is a component name. The scope block in reverse-engineering-timestamp.md uses these names exactly as written here. "Locked by tests" lists the visible text, roles and structure that the existing tests assert. Under the team rule "never change an existing test assertion", a restyle must keep them.

## Frontend shell

### App
- **File**: `frontend/src/App.jsx` (92 lines)
- **Responsibility**: maps `window.location.pathname` to a page id. Holds the name (via `name.js`) and the `isChangingName` flag. Shows `NameGate` in place of a page that needs a name (`book`, `myBookings`, `find`) or while Change is active. Renders `<TopBar/>` and then the page. Listens to `popstate`. After saving a name, moves focus to `main h1`.
- **Depends on**: TopBar, NameGate, every page, name.js.
- **Locked by tests**: the pages need a name first. Unknown paths fall back to Rooms.

### TopBar
- **File**: `frontend/src/components/TopBar.jsx` (55 lines)
- **Responsibility**: renders `<header className="top-bar">`, the banner, with these parts:
  - `<span className="app-name">Room Booker</span>`
  - `<nav className="top-nav" aria-label="Main">` with five `<a className="top-nav-link">` links
  - `<ApiBadge/>`
  - once a name is stored: `.user-name-area` holding `.user-name` and a `.link-button` "Change" button
- **Depends on**: ApiBadge; `onNavigate` from App.
- **Locked by tests**: banner text "Room Booker"; the links "Rooms", "Book", "My bookings", "Day" and "Find", with `href` `/`, `/book`, `/my-bookings`, `/day` and `/find`; `aria-current="page"` on the current link; the name text and a "Change" button in the banner; "API connected" in the banner.

### ApiBadge
- **File**: `frontend/src/components/ApiBadge.jsx` (33 lines)
- **Responsibility**: calls `GET /api/health` once. Shows "Checking API", then "API connected" or "API not reachable". Renders `<span className="badge badge-{state}" role="status">` with a decorative `.badge-dot`.
- **Depends on**: api.js.
- **Locked by tests**: the three texts and `role="status"`. The deploy smoke step also checks "API connected" by eye.

### NameGate
- **File**: `frontend/src/components/NameGate.jsx` (67 lines)
- **Responsibility**: the "Who are you?" page (`main.page.name-gate`). The form has a "Your name" field with a hint, refuses a blank name or one over 100 characters with an inline `role="alert"`, and focuses the field.
- **Depends on**: name.js (`NAME_MAX_LENGTH`).
- **Locked by tests**: heading "Who are you?"; label "Your name"; button "Continue"; the error texts; `aria-invalid`; the focus rules.

## Pages

### RoomsPage
- **File**: `frontend/src/pages/RoomsPage.jsx` (77 lines). Route `/`.
- **Responsibility**: loads `GET /api/rooms` and shows `table.room-table` (Name, Capacity) or one of the loading, empty or error messages. Below the table it shows `RoomForm`. New rooms are inserted sorted by name.
- **Depends on**: api.js, RoomForm.
- **Locked by tests**: h1 "Rooms"; "Loading rooms..."; "No rooms yet. Add the first one below."; "Could not load rooms."; table rows read as `cell` (so the name stays `<td>`, not `<th scope="row">`); the capacity cell is the bare number ("8").

### RoomForm
- **File**: `frontend/src/components/RoomForm.jsx` (80 lines)
- **Responsibility**: `section.room-form-section` with h2 "Add a room" and `form.room-form` holding Name (`#room-name`), Capacity (`#room-capacity`, number) and the "Add room" / "Adding..." button. On success it shows `role="status"` "Room X added." and clears the form. On error it shows the API detail in `role="alert"`.
- **Depends on**: api.js.
- **Locked by tests**: the labels "Name" and "Capacity"; the button names; the message texts; the body sent `{name, capacity}`.

### BookPage
- **File**: `frontend/src/pages/BookPage.jsx` (53 lines). Route `/book`, which needs a name.
- **Responsibility**: h1 "Book a room". Loads the rooms, then shows `BookingForm`. Otherwise shows "Loading rooms...", "Could not load rooms." or "There are no rooms yet." with a link to Rooms (`href="/"`).
- **Depends on**: api.js, BookingForm.

### BookingForm
- **File**: `frontend/src/components/BookingForm.jsx` (161 lines)
- **Responsibility**: `form.booking-form` with:
  - the Room select (`#booking-room`, options "Name (capacity)")
  - two `fieldset.date-time` groups, Start and End, each with a date input and a quarter-hour select; the end follows the start by one hour until edited
  - the hint "Times are on the quarter hour..."
  - the "Book" / "Booking..." button
  
  Success shows `role="status"` "Booked Room, start to end." with a link to My bookings, which receives focus. An error shows the API detail in `role="alert"`.
- **Depends on**: api.js, times.js.
- **Locked by tests**: the labels "Room", "Start date", "Start time", "End date" and "End time"; the 96 quarter-hour options; the defaults; the success text and link; the 409 detail text.

### MyBookingsPage
- **File**: `frontend/src/pages/MyBookingsPage.jsx` (173 lines). Route `/my-bookings`, which needs a name.
- **Responsibility**: h1 "My bookings" (focus target). Shows `table.booking-table` (Room, Start, End, visually-hidden Actions) of `BookingRow`s sorted by start, or one of the loading, empty ("You have no bookings yet." plus a link to Book) or error states. It manages the confirm, cancelling, row errors and started rows, and shows the page message ("Booking cancelled." or the 404 detail).
- **Depends on**: api.js, BookingRow.
- **Locked by tests**: the row cells' first three texts are room, `YYYY-MM-DD HH:MM` start and end; the button names; focus moves to h1 after a cancel.

### BookingRow
- **File**: `frontend/src/components/BookingRow.jsx` (111 lines)
- **Responsibility**: `tr.booking-row` with three `<td>`s and `td.booking-actions`. That cell shows one of:
  - `.booking-state` "In progress";
  - `.booking-confirm` "Cancel this booking?" with "Yes, cancel" / "Cancelling..." and `.secondary-button` "No";
  - `.secondary-button` "Cancel", with `aria-label` "Cancel booking: Room, start".
  
  A `.row-error` alert can appear under it. Escape or No returns focus to Cancel.
- **Depends on**: nothing; its own `shownTime` duplicates the one in `times.js`.

### DayPage
- **File**: `frontend/src/pages/DayPage.jsx` (108 lines). Route `/day`, no name needed.
- **Responsibility**: h1 "Room day". `form.day-form` holds a Room select (`#day-room`), a Date input and a "Show" / "Loading..." button. It shows the loading, empty or error states and `DaySlots`.
- **Depends on**: api.js, DaySlots, times.js.

### DaySlots
- **File**: `frontend/src/components/DaySlots.jsx` (28 lines)
- **Responsibility**: `ul.day-slots` of `li.day-slot.day-slot-{free|booked}`, each with `.day-slot-time` "HH:MM - HH:MM" and `.day-slot-status` "Free" or "Booked" in words. A free whole day shows "Free all day (00:00 - 24:00)" instead. This is a text list. The mockup's colour timeline ("When rooms are free") is not built, and README marks it as a stretch goal.
- **Locked by tests**: list items as text; the "Free all day" text.

### FindPage
- **File**: `frontend/src/pages/FindPage.jsx` (12 lines). Route `/find`, which needs a name.
- **Responsibility**: h1 "Find a room" and `RoomFinder`.

### RoomFinder
- **File**: `frontend/src/components/RoomFinder.jsx` (231 lines)
- **Responsibility**: reuses `form.booking-form` with a People input (`#find-people`), Start and End fieldsets and a "Find" / "Finding..." button. Results are `ul.finder-results` of `li.finder-row`, each with `.finder-room`, `.finder-seats` ("N seats") and a "Book this room" button. A 409 removes the row and shows the detail. Any search change clears the results.
- **Depends on**: api.js, times.js.
- **Locked by tests**: the result rows' text "Atlas 8 seats Book this room"; the 409 detail; "Finding rooms..."; "No room is free for N people at that time."

## Frontend modules

### api.js
The fetch wrapper and endpoint helpers. See api-documentation.md.

### name.js
Stores the name in `sessionStorage` under `roombooker.name`.

### times.js
Provides `QUARTER_HOURS`, `nextQuarterHour`, `oneHourAfter`, `defaultTimes`, `apiTime`, `shownTime` and `bookedMessage`. Used by BookingForm and RoomFinder.

### styles.css
The only stylesheet; see code-structure.md under Styling. It is imported once in `main.jsx`.

## Backend

### api
`backend/roombooker/api.py`: routes, error handlers, request log middleware, the `now()` clock, and the lifespan that runs `db.migrate()`. Depends on rooms, bookings, availability and db.

### rooms
`backend/roombooker/rooms.py`: room name and capacity rules (pure).

### bookings
`backend/roombooker/bookings.py`: caller name, booking body, time rules and id parsing (pure).

### availability
`backend/roombooker/availability.py`: whole-number parsing, the day window and day slots (pure). Depends on bookings (`ID_TEXT`, `MAX_ID`).

### db
`backend/roombooker/db.py`: SQLite and PostgreSQL connections, schema steps 1-2 (tables; the overlap triggers or exclusion constraint), and all SQL.

## Operations

### smoke_check
`backend/scripts/smoke_check.py`: checks the deployed app through nginx. Run by hand after a deploy.

### watch_health
`backend/scripts/watch_health.py`: a health poller with log lines, a warning after 3 failures, and a 99% office-hours SLO report.

### pg_overlap_check
`backend/scripts/pg_overlap_check.py`: concurrency checks of the PostgreSQL guard. Run in CI and by hand.

### web image
`frontend/Dockerfile` + `frontend/nginx.conf`: builds the app with node 24, then serves it from nginx-unprivileged on 8080. Proxies `/api/`, returns JSON 503 when the API is down, and uses SPA `try_files`.

### api image
`backend/Dockerfile`: python 3.12-slim with tzdata. Installs `.[postgres]`, runs as a non-root user, and starts uvicorn on 8000 with no access log.

### compose deploy
`docker-compose.yml`: services db, api and web with health checks, capped logs and the `pgdata` volume. Only web publishes a port.

### CI workflow
`.github/workflows/ci.yml`: the verify, postgres and images jobs.

### Makefile
`Makefile`: setup, backend, frontend, test and verify.

## Navigation today and the mockups

**How navigation works today.** Routing is home-grown, in `App.jsx` with no router library:
- `PATHS` maps the page ids to `/`, `/book`, `/my-bookings`, `/day` and `/find`.
- TopBar links are real `<a href>`s whose click handler calls `preventDefault` and `App.navigate(id)`. That runs `history.pushState`, closes the name gate, and sets the page. Back and forward work through `popstate`.
- Links inside pages (messages, empty states) are plain `<a href>`s and load the whole page again.
- Link order is Rooms, Book, My bookings, Day, Find. Rooms is the home page `/`.
- The current link is underlined and bold through `[aria-current="page"]`.

**How the mockups differ** (`docs/ui/*.html`), item by item:

| Area | Today | Mockup | Constraint |
|---|---|---|---|
| Header | grey `--surface` bar; text app name; links; badge pushed right; name + Change | white bar with bottom border; inner container max 1200px, padding 12px 32px; calendar icon + bold "Room Booker"; pill links (current: `#EEF1FC` bg, `#1F338F` text, 600); "Booking as" label + name input on the right | Keep the Day and Find links, the badge and Change (tests). An icon can be a CSS or inline decoration only if no test text changes. |
| Nav order | Rooms, Book, My bookings, Day, Find | Book, Rooms, My bookings | Tests check link names and `href`s, not order. Rooms stays at `/`. |
| Name | separate "Who are you?" page; name text + Change in header | always-visible "Booking as" input | The gate and Change are tested and must stay. Styling the name area to look like "Booking as" is CSS or wording only. |
| Page body | `.page` max 48rem, padding 1rem, h1 1.5rem | max 1200px, padding 40px 32px 56px, column gap 24px; h1 30px/700, letter-spacing -0.02em; subtitle 15px muted | CSS only |
| Cards and forms | plain forms; fieldsets with grey border | white cards, 1px `#E4E4E0` border, radius 12px, padding 20px; inputs 44px high, radius 8px, border `#D6D6D1`; labels 13px/500 `#4A4F57`; primary button `#2F4AD0`, 600, radius 8px | CSS only |
| Tables | `border-collapse` rows, muted header | white card table, radius 12px; header 12px uppercase `#5F6368` on `#FAFAF8`; cells padding 14px 20px; row borders `#EDEDE9` | Keep `<td>` (tests read cells). Keep the column texts. |
| Messages | coloured text only | alert box `#FCEEEE` / border `#F2C9C6`, title `#8C1D18`; success box `#EAF5EE` / border `#C4E3CF`, text `#174F2B`; radius 10px with an icon | Keep `role`, the texts and the "! " prefix span. An icon can be done with CSS. |
| Rooms page | table, then "Add a room" form | "Add a room" card above the table, "N rooms" h2, Remove buttons, "Booked today" column | No Remove and no "Booked today" (README). The empty text says "below", so leave the DOM order alone; a visual reorder would contradict it. |
| My bookings | Room / Start / End text cells | Room + "Seats N", Date, Time, "Book a room" button in the header, success banner, dashed empty-state card | Cell texts are tested. Empty-state text "You have no bookings yet." plus the Book link stays. |
| Book page | Room select + Start/End fieldsets | Date/From/To/People row, room result cards with Free/Taken pills, day timeline | People/Find and the timeline are stretch features already on /find and /day. Do not merge them into Book (README). |
| Font | system-ui stack | Inter 400-700 via Google Fonts `<link>` | Delivery method open (see code-quality-assessment.md) |
