# Architecture: Room Booker

## Architecture Analysis

### System Overview

Room Booker is a two-tier web application in one repository:
- a **React single-page app**, `frontend/`, built by Vite;
- a **FastAPI service**, `backend/roombooker`, on one relational database: SQLite in development, PostgreSQL in the deploy.

The browser only ever talks to `/api` on its own origin. In development the Vite dev server forwards `/api` to port 8000. In the deploy, nginx serves the built app on port 8080 and forwards `/api/` to the `api` container.

### Architectural Style

The style is a **modular monolith with a layered backend**. The evidence:
- `api.py` is the only HTTP layer. Every route lives under `/api`.
- `rooms.py`, `bookings.py` and `availability.py` are pure rule modules, with no I/O, no framework and no clock.
- `db.py` is the only module that touches the database. It uses plain SQL with no ORM.

The frontend is a page/component tree with one fetch wrapper (`api.js`). It has no router library, no state library and no CSS framework.

### Component Relationships

```mermaid
flowchart LR
  subgraph Browser
    main[main.jsx] --> App[App.jsx]
    App --> TopBar
    TopBar --> ApiBadge
    App --> NameGate
    App --> Pages[Pages: Rooms, Book, MyBookings, Day, Find]
    Pages --> Components[RoomForm, BookingForm, BookingRow, DaySlots, RoomFinder]
    Pages --> apijs[api.js]
    Components --> apijs
    ApiBadge --> apijs
    apijs --> namejs[name.js sessionStorage]
    css[styles.css] -.-> App
  end
  apijs -->|HTTP /api same origin| Proxy[Vite proxy or nginx]
  Proxy --> API[api.py FastAPI]
  API --> Rules[rooms.py, bookings.py, availability.py]
  API --> DB[db.py]
  DB --> SQLite[(SQLite file)]
  DB --> PG[(PostgreSQL 17.6)]
```
<!-- Text fallback: main.jsx renders App. App renders TopBar (with ApiBadge), then either NameGate or one of five pages. Pages and their components call api.js, which reads name.js for X-User and sends every call to /api on the same origin. styles.css is imported once by main.jsx. The Vite proxy (development) or nginx (deploy) forwards /api to api.py. api.py validates input through the pure rule modules and reads and writes only through db.py. db.py uses a SQLite file, or PostgreSQL when DATABASE_URL is set. -->

### Deployment View

```mermaid
flowchart LR
  User[Browser] -->|8080| web[web: nginx-unprivileged 1.29, static dist + /api proxy]
  web -->|/api/ to api:8000| api[api: python 3.12 + uvicorn]
  api -->|DATABASE_URL| db[(db: postgres 17.6, volume pgdata)]
```
<!-- Text fallback: Docker Compose runs three services. web (nginx, port 8080, bound to 127.0.0.1 by default) serves the built frontend and proxies /api/ to api on port 8000. When api is down, nginx answers JSON 503 {"detail": "API not reachable."}. api reaches db (PostgreSQL 17.6, named volume pgdata) through DATABASE_URL. Only web publishes a port. -->

### Data Flow

1. A page mounts and calls `api.js`. `api.js` adds `X-User` from `sessionStorage` when a name is stored.
2. `api.py` checks the input in a fixed order. The order is name (400), body shape (422), room exists (404), time rules (422). Rule modules raise typed errors, and `api.py` maps each to a status and `{"detail"}`.
3. `db.py` runs one transaction per call. Writes use `BEGIN IMMEDIATE` on SQLite and `SELECT ... FOR UPDATE` on the room row in PostgreSQL. The database guard (trigger or exclusion constraint) decides the overlap and becomes a 409.
4. `api.js` returns the JSON body. On an error it throws an `Error` whose message is `detail` (or "API not reachable") and that carries `status`. The page shows the message in a `role="alert"` paragraph, or a success text in a `role="status"` paragraph.

### Key Design Decisions

- **The no-overlap rule is enforced by the database**, on SQLite and on PostgreSQL. It is not only a Python pre-check. This is a team-mandated rule.
- **Schema changes only add**, through numbered `STEPS` in `db.py`, so an older build still runs on a newer schema. Rollback means redeploying the previous commit.
- **No sign-in.** The identity is the trimmed `X-User` name. The frontend keeps it in `sessionStorage` only.
- **Same-origin `/api`**, so there is no CORS middleware.
- **One stylesheet.** All styles are plain CSS in `frontend/src/styles.css`, imported once in `main.jsx`. Components use class names only and have no inline styles.
- **No router library.** `App.jsx` maps `window.location.pathname` to a page and uses `history.pushState`. nginx's `try_files` serves `index.html` for `/book`, `/my-bookings`, `/day` and `/find`.

### Improvement Opportunities

- In-page links (`<a href>` in messages and empty states) cause full page loads. Only `TopBar` uses `App.navigate`. See code-quality-assessment.md.
- Three pages repeat the same rooms-loading effect. A shared hook would remove the duplication. Not needed for a restyle.
- **Design tokens.** `styles.css` already uses CSS custom properties (`--text`, `--muted`, `--border`, `--surface`, `--accent`, `--success`, `--error`). This is the natural place to bring in the mockup palette with very little churn.

## Interaction Diagrams

### Book a room (with the 409 path)

```mermaid
sequenceDiagram
  actor Staff
  participant App as App.jsx
  participant Gate as NameGate
  participant Book as BookPage + BookingForm
  participant Client as api.js
  participant API as api.py
  participant DB as db.py
  Staff->>App: open /book
  App->>Gate: no stored name, show Who are you?
  Staff->>Gate: enter name, Continue
  Gate->>App: onSave(name), stored in sessionStorage
  App->>Book: render BookPage
  Book->>Client: getJson /api/rooms
  Client->>API: GET /api/rooms
  API->>DB: list_rooms()
  DB-->>Book: rooms
  Staff->>Book: choose room, start, end, press Book
  Book->>Client: createBooking(room_id, start, end)
  Client->>API: POST /api/bookings with X-User
  API->>API: caller name, body, room, time rules
  API->>DB: create_booking() in one write transaction
  alt free
    DB-->>API: booking row
    API-->>Book: 201 booking
    Book-->>Staff: status "Booked Atlas, ... to ..." with My bookings link
  else overlap refused by database guard
    DB-->>API: BookingOverlap
    API-->>Book: 409 detail "That room is already booked at that time."
    Book-->>Staff: alert with the detail
  end
```
<!-- Text fallback: Staff opens /book. With no stored name, App shows NameGate. After Continue, the name is saved to sessionStorage and BookPage loads the rooms. On Book, BookingForm calls createBooking. api.js sends POST /api/bookings with X-User. api.py checks the name, then the body, the room and the time rules, and calls db.create_booking in one write transaction. On success it answers 201 and the page shows "Booked <room>, <start> to <end>." with a My bookings link. When the database guard refuses an overlap, it answers 409 with the detail "That room is already booked at that time.", which the page shows in an alert. -->

### Cancel one of my bookings

```mermaid
sequenceDiagram
  actor Staff
  participant Page as MyBookingsPage
  participant Row as BookingRow
  participant Client as api.js
  participant API as api.py
  participant DB as db.py
  Page->>Client: listMyBookings()
  Client->>API: GET /api/bookings/mine with X-User
  API->>DB: list_bookings_for(name, now)
  DB-->>Page: bookings not yet ended
  Staff->>Row: Cancel
  Row-->>Staff: "Cancel this booking?" Yes, cancel / No (focus on No)
  Staff->>Row: Yes, cancel
  Row->>Client: cancelBooking(id)
  Client->>API: DELETE /api/bookings/{id}
  API->>DB: cancel_booking(id, name, now)
  alt deleted
    API-->>Page: 204, row removed, status "Booking cancelled.", focus h1
  else 403 / 409 / 404
    API-->>Page: detail, shown next to the row (409 marks it In progress, 404 removes it)
  end
```
<!-- Text fallback: MyBookingsPage lists the caller's bookings that have not ended. Pressing Cancel on a row shows an inline confirm with focus on No. "Yes, cancel" sends DELETE /api/bookings/{id}. db.cancel_booking deletes the row only when the caller owns it and it has not started. 204 removes the row and shows "Booking cancelled." with focus moved to the heading. 403 shows the detail next to the row. 409 also marks the row "In progress". 404 removes the row and shows the detail above the list. -->

### Health badge

```mermaid
sequenceDiagram
  participant Badge as ApiBadge
  participant API as api.py
  Badge->>API: GET /api/health (once on mount)
  alt 200 and status ok
    API-->>Badge: {"status": "ok"}, show "API connected"
  else error or network failure
    API-->>Badge: show "API not reachable"
  end
```
<!-- Text fallback: ApiBadge shows "Checking API", then asks GET /api/health once. It shows "API connected" only for a 200 whose body has status "ok". Any other answer, or a network failure, shows "API not reachable". The badge has role="status" and a decorative dot. -->
