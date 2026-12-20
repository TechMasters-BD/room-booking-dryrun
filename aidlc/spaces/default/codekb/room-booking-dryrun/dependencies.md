# Dependencies: Room Booker

## External Dependencies

Versions and purposes are listed once, in technology-stack.md. How each dependency is used:

| Dependency | Used by | Kind |
|---|---|---|
| fastapi, uvicorn | `backend/roombooker/api.py`; Makefile `backend`; API image CMD | runtime |
| psycopg[binary] | `db.py`, imported only when `DATABASE_URL` is PostgreSQL | optional runtime (deploy) |
| httpx | `fastapi.testclient` in `backend/tests/conftest.py`; `backend/scripts/smoke_check.py`, `watch_health.py` | dev / operations |
| pytest, ruff | `make verify`, CI | dev |
| react, react-dom | every `frontend/src/*.jsx` | runtime |
| vite, @vitejs/plugin-react | `make frontend`, `make verify`, web image build | build |
| vitest, jsdom, @testing-library/* | `frontend/src/**/*.test.*`, `src/test/setup.js` | dev |
| PostgreSQL `btree_gist` extension | schema step 2 (exclusion constraint) | database |

**External network services: none at runtime.** The mockups reference the Google Fonts CSS endpoint. Adopting that as-is would add the app's first third-party runtime request.

## Internal Dependencies

### Backend module graph

```mermaid
flowchart LR
  api[api.py] --> rooms[rooms.py]
  api --> bookings[bookings.py]
  api --> availability[availability.py]
  api --> db[db.py]
  availability --> bookings
  pgcheck[scripts/pg_overlap_check.py] --> db
  pgcheck --> availability
```
<!-- Text fallback: api.py imports rooms, bookings, availability and db. availability.py imports ID_TEXT and MAX_ID from bookings.py. scripts/pg_overlap_check.py imports db and availability. smoke_check.py and watch_health.py import no project module; they use httpx only. There are no cycles. -->

### Frontend module graph

```mermaid
flowchart LR
  main[main.jsx] --> App[App.jsx]
  main --> css[styles.css]
  App --> TopBar
  App --> NameGate
  App --> namejs[name.js]
  App --> RoomsPage
  App --> BookPage
  App --> MyBookingsPage
  App --> DayPage
  App --> FindPage
  TopBar --> ApiBadge
  ApiBadge --> apijs[api.js]
  NameGate --> namejs
  RoomsPage --> RoomForm
  RoomsPage --> apijs
  RoomForm --> apijs
  BookPage --> BookingForm
  BookPage --> apijs
  BookingForm --> apijs
  BookingForm --> timesjs[times.js]
  MyBookingsPage --> BookingRow
  MyBookingsPage --> apijs
  DayPage --> DaySlots
  DayPage --> apijs
  DayPage --> timesjs
  FindPage --> RoomFinder
  RoomFinder --> apijs
  RoomFinder --> timesjs
  apijs --> namejs
```
<!-- Text fallback: main.jsx imports App.jsx and styles.css. App imports TopBar, NameGate, name.js and the five pages. TopBar imports ApiBadge, which imports api.js. NameGate imports name.js. RoomsPage uses RoomForm and api.js. BookPage uses BookingForm and api.js. BookingForm uses api.js and times.js. MyBookingsPage uses BookingRow and api.js. DayPage uses DaySlots, api.js and times.js. FindPage uses RoomFinder, which uses api.js and times.js. api.js imports name.js. There are no cycles, and no component imports CSS other than main.jsx. -->

### Cross-package

The frontend depends on the backend only through the HTTP contract in api-documentation.md, which is same-origin `/api`. The transport between them is the Vite proxy (`vite.config.js`) or nginx (`frontend/nginx.conf`).

## Blast Radius for a Frontend Restyle

- **`frontend/src/styles.css`** is the primary change surface. It is imported only by `main.jsx`, and no test reads CSS.
- **Small JSX changes** (wrappers, class names, an icon) touch only the component edited. Every page and component test renders the real markup, so any change to visible text, roles, labels, cell structure or link names breaks assertions.
- **`frontend/index.html`** would change only if a font `<link>` is added there instead of in CSS.
- **Unaffected:** the backend, the API contract, the Docker images (except the build output), CI and the scripts. One caveat: `smoke_check.py` looks for `<div id="root">` in `/`, so that element must stay in `index.html`.
