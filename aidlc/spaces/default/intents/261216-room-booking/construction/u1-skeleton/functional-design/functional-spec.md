# Functional Specification — U1 `u1-skeleton`

Sources: `unit-of-work.md` (U1), `unit-of-work-story-map.md`, `stories.md` (US1.1, US1.2, US5.1), `requirements.md`, `components.md`, `contract-summary.md` (C1, C2), `mockups.md` (M0, M2) and `interaction-spec.md` (ApiBadge, RoomForm), `entities.md` and `rules.md` in this folder.

U1 is the walking skeleton: the thinnest slice that runs through every layer. It implements US1.1, US1.2 and the development half of US5.1 from `stories.md`. It ends when `make verify` passes and the team approves the checkpoint.

## Scope

| In U1 | Not in U1 |
|---|---|
| Backend and frontend projects, `Makefile` (setup, backend, frontend, test, verify) | Name entry, X-User (U2) |
| `GET /api/health`, ApiBadge | Booking routes and pages (U2, U3) |
| Database chosen by `DATABASE_URL`; `rooms` and `bookings` tables | No-overlap guard (U2) |
| `POST /api/rooms`, `GET /api/rooms` | Availability (U4) |
| Top bar (M0) with only the Rooms link; Rooms page (M2) | Docker, CI (U5) |

## Workflows

### W1 Start the API

1. Read `DATABASE_URL`. Empty means the SQLite file (default `backend/roombooker.db`, git-ignored); set means PostgreSQL.
2. Create the `rooms` and `bookings` tables if missing (BR3.2, BR3.3).
3. Serve `/api` routes. A database that cannot be reached at start stops the API with a clear log line (fail fast).

### W2 Health check (US5.1)

1. `GET /api/health` answers 200 `{"status": "ok"}` without the database (BR2.1).

### W3 Create a room (US1.1)

1. Read the JSON body. Not JSON or not an object: 422 (BR3.1).
2. Trim the name; empty or missing: 422 (BR1.1).
3. Capacity not a whole number ≥ 1: 422 (BR1.2).
4. Insert. The database refuses a name equal ignoring case: 409 (BR1.3).
5. Answer 201 with id, name, capacity (BR1.4).

### W4 List rooms (US1.2)

1. Read all rooms sorted by name ignoring case; answer 200 with the list, possibly empty (BR1.5).

### W5 Open the page (WebApp)

1. The top bar shows "Room Booker", the Rooms link (current page marked) and the ApiBadge.
2. ApiBadge runs BR2.2 once.
3. The Rooms page loads the list: "Loading rooms..." then the table, the empty message, or "Could not load rooms." (BR1.7).
4. RoomForm: Name and Capacity fields and "Add room". While sending: "Adding..." and disabled. On 201: room added to the table, "Room <name> added.", form cleared. On 4xx: detail shown below the form, inputs kept (BR1.7).

## State machines

ApiBadge: `checking` → `connected` (200 with status ok) or `not reachable` (anything else). It does not change again until the page reloads.

RoomForm: `idle` → `sending` → `idle` (success, cleared) or `error` (detail shown, inputs kept) → `sending` on the next submit.

Room has no lifecycle beyond created (never edited or removed).

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
  ROOM ||--o{ BOOKING : "is booked by"
  ROOM {
    int id
    string name
    int capacity
  }
  BOOKING {
    int id
    int room_id
    string user_name
    datetime start_at
    datetime end_at
  }
```

Text alternative: one Room has zero or more Bookings; each Booking belongs to one Room.

## Rules summary (derived from `rules.md`)

- Rooms: BR1.1 name required, BR1.2 capacity whole number ≥ 1, BR1.3 unique name ignoring case (database, 409), BR1.4 201 with the room, BR1.5 list by name, BR1.6 persisted, BR1.7 page messages.
- Health and badge: BR2.1, BR2.2.
- Shared: BR3.1 `{"detail": ...}` errors, BR3.2 create-if-missing and additive changes, BR3.3 time storage.

## Frontend components

| Component | Where | Uses | Props and state |
|---|---|---|---|
| App | root | TopBar, RoomsPage | current page (only Rooms in U1) |
| TopBar | every page | ApiBadge | links to pages that exist |
| ApiBadge | top bar | `GET /api/health` | state: checking, connected, not reachable; `role="status"` |
| RoomsPage | `/` | `GET /api/rooms`, RoomForm | state: loading, rooms, load error |
| RoomForm | Rooms page | `POST /api/rooms` | prop `onCreated(room)`; state: name, capacity, sending, message |

All calls go through one small `api.js` helper that returns the JSON body or throws an error carrying the `detail` text. Text is plain English in the code. Styles only in `frontend/src/styles.css`.

## Test plan (tests first)

| Behaviour | Test | Rules |
|---|---|---|
| Health answers ok | pytest via httpx | BR2.1 |
| Create room 201; empty name 422; capacity 0, -1, 2.5, "8" 422; "atlas" after "Atlas" 409; bad JSON 422 with detail | pytest | BR1.1–BR1.4, BR3.1 |
| List empty, then sorted by name | pytest | BR1.5 |
| Rooms still there after reopening the database | pytest (new connection to the same SQLite file) | BR1.6 |
| Database refuses a second name equal ignoring case on a direct insert | pytest against `db.py` | BR1.3 |
| `bookings` table refuses end ≤ start | pytest against `db.py` | BR3.3 |
| Badge: connected, not reachable (network error, 500) | Vitest + Testing Library, mocked fetch | BR2.2 |
| Rooms page: loading, empty, list, add success, 409 detail with inputs kept | Vitest + Testing Library | BR1.7 |

## Checkpoint

`make verify` passes (ruff, backend tests, frontend tests, frontend build); the team sees the demo in `bolt-plan.md` B1.
