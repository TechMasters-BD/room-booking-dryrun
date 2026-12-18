# Components — Room Booker

Sources: `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/practices-discovery/team-practices.md`, answers in `domain-design-questions.md` (Q1 = A, Q2 = A). Decisions are logged in `decisions.md`.

These are logical building blocks. The team layout still holds: every route lives in `backend/roombooker/api.py` under `/api`, and only `backend/roombooker/db.py` talks to the database. Each backend block is a group of routes in `api.py`, functions in `db.py` over its own table, and (for Bookings) a pure rules module. Deployment grouping is decided in Units Generation.

## Part A — Catalogue

```yaml
components:
  - name: WebApp
    summary: React pages Sam uses to set their name, manage rooms, book, see and cancel bookings, and find free times
    behaviour: >
      Asks for Sam's name before any booking call and keeps it in session storage; sends it as
      the X-User header on every API call. Shows the API detail message on any failed call and
      says clearly when a room is already booked (409). Shows the API badge from the health
      check. Offers only quarter-hour times. Plain JavaScript, plain CSS, plain English text.
    responsibilities:
      - Name entry and the X-User header (FR6.1)
      - Rooms, Book and My bookings pages (FR6.2-FR6.4)
      - Error display (FR6.5) and API badge (FR6.6)
      - Day view and Find a room pages (FR7.1, FR7.2, stretch)
    depends_on:
      - component: Rooms
        interaction: list and create rooms
        style: sync
      - component: Bookings
        interaction: create, list own, and cancel bookings
        style: sync
      - component: Availability
        interaction: day slots and room finder (stretch)
        style: sync
      - component: Health
        interaction: API badge
        style: sync
    dependents: []
    external_dependencies: []
    entities: []

  - name: Rooms
    summary: Owns the list of meeting rooms
    behaviour: >
      Creates a room with a non-empty name and a whole-number capacity of at least 1; refuses a
      duplicate name with 409 (enforced by a unique constraint in the database). Lists all
      rooms. Rooms are never edited or removed (out of scope). All errors are JSON
      {"detail": "<message>"}.
    responsibilities:
      - POST /api/rooms and GET /api/rooms (FR1.1, FR1.2)
      - The rooms table and its unique name constraint
      - Answering whether a room id exists, for Bookings and Availability
    depends_on: []
    dependents:
      - component: WebApp
        interaction: list and create rooms
      - component: Bookings
        interaction: check the room exists before booking (404 otherwise)
      - component: Availability
        interaction: read room capacity and existence
    external_dependencies:
      - name: SQLite (development) / PostgreSQL (deploy), chosen by DATABASE_URL
        kind: database
        purpose: store rooms so they survive a restart (NFR5)
    entities:
      - name: Room
        identifier: id
        attributes: [id, name, capacity]

  - name: Bookings
    summary: Owns bookings and every booking rule, including no overlap
    behaviour: >
      Requires a non-empty X-User (400). Refuses an unknown room (404). A pure-Python rules
      module checks, with no database, that start and end are on the quarter hour, end is after
      start, the length is at most 2 hours, and start is not in the past (422 with a detail
      message); bookings may cross midnight and any time of day is allowed. The database
      constraint on the bookings table refuses any overlap for the same room (touching is
      allowed) on SQLite and PostgreSQL, and that refusal is returned as 409 "room is already
      booked"; of two simultaneous overlapping requests exactly one succeeds. Lists the caller's
      own bookings by start time. Cancel deletes the booking; only its owner may cancel (403),
      an unknown id is 404.
    responsibilities:
      - POST /api/bookings, GET /api/bookings/mine, DELETE /api/bookings/{id} (FR2.x, FR3.x, FR4.1)
      - The booking rules module (FR2.2-FR2.4, FR2.6)
      - The bookings table and its no-overlap constraint (FR2.5, NFR1)
    depends_on:
      - component: Rooms
        interaction: check the room exists before booking
        style: sync
    dependents:
      - component: WebApp
        interaction: create, list own, and cancel bookings
      - component: Availability
        interaction: read bookings of a room for a day or a time range
    external_dependencies:
      - name: SQLite (development) / PostgreSQL (deploy), chosen by DATABASE_URL
        kind: database
        purpose: store bookings and enforce no overlap (NFR1, NFR5)
    entities:
      - name: Booking
        identifier: id
        attributes: [id, room_id, user_name, start, end]
        references:
          - entity: Room
            owned_by: Rooms
            relationship: each Booking is for one Room

  - name: Availability
    summary: Read-only views of free time (stretch)
    behaviour: >
      For a room and a date, returns booked and free slots from 00:00 to 24:00, clipping bookings
      that cross midnight to the day; 404 for an unknown room. For a group size and a start and
      end that pass the booking time rules, returns rooms with capacity at least the group size
      and no overlapping booking; 422 for a group size below 1 or bad times. Owns no data and
      changes nothing.
    responsibilities:
      - Day slots endpoint (FR7.1)
      - Find a room endpoint (FR7.2)
    depends_on:
      - component: Rooms
        interaction: read rooms and capacities
        style: sync
      - component: Bookings
        interaction: read bookings and reuse the time rules
        style: sync
    dependents:
      - component: WebApp
        interaction: day slots and room finder (stretch)
    external_dependencies: []
    entities: []

  - name: Health
    summary: Says the API is up
    behaviour: >
      GET /api/health answers 200 {"status": "ok"}. It does not touch the database (a shallow
      check), so the badge shows whether the API process answers.
    responsibilities:
      - GET /api/health (FR5.1)
    depends_on: []
    dependents:
      - component: WebApp
        interaction: API badge
    external_dependencies: []
    entities: []
```

## Part B — Human-readable view

### Component Diagram

```mermaid
graph LR
  WebApp -->|list and create rooms| Rooms
  WebApp -->|book, list own, cancel| Bookings
  WebApp -->|day slots, room finder| Availability
  WebApp -->|API badge| Health
  Bookings -->|room exists| Rooms
  Availability -->|rooms and capacity| Rooms
  Availability -->|bookings and time rules| Bookings
```

Text alternative: WebApp calls Rooms, Bookings, Availability and Health. Bookings calls Rooms to check a room exists. Availability calls Rooms and Bookings. No cycles.

### Component Summary

| Component | Purpose | Depends On | Dependents | Entities Owned |
|---|---|---|---|---|
| WebApp | Pages Sam uses | Rooms, Bookings, Availability, Health | — | — |
| Rooms | Meeting room list | — | WebApp, Bookings, Availability | Room |
| Bookings | Bookings and every booking rule | Rooms | WebApp, Availability | Booking |
| Availability | Free time views (stretch) | Rooms, Bookings | WebApp | — |
| Health | API up check | — | WebApp | — |

### Entity Ownership

| Entity | Owning Component | Identifier | Attributes | References |
|---|---|---|---|---|
| Room | Rooms | id | id, name, capacity | — |
| Booking | Bookings | id | id, room_id, user_name, start, end | Room (Rooms): each Booking is for one Room |

### External Dependencies

| Component | Dependency | Kind | Purpose |
|---|---|---|---|
| Rooms | SQLite / PostgreSQL via `DATABASE_URL` | database | store rooms; unique name |
| Bookings | SQLite / PostgreSQL via `DATABASE_URL` | database | store bookings; no-overlap constraint |

### Rationale

| Component | Why it is a separate building block |
|---|---|
| WebApp | Different runtime (browser), language (JavaScript) and test tools (Vitest) from the backend |
| Rooms | Distinct data (rooms table) and the simplest lifecycle; part of the walking skeleton U1 |
| Bookings | Holds the only complex rules and the concurrency guarantee; changes for different reasons than rooms |
| Availability | Stretch scope with a later delivery date; read-only, so it can be added without touching booking writes |
| Health | Part of the skeleton; must answer even when nothing else is built |

Shared database module: `db.py` holds the SQL for both tables because the team layout says only it talks to the database. Ownership still holds by table: only Rooms functions write `rooms`, only Bookings functions write `bookings`.

**Alternatives Rejected**: one Booking API block (Q1 = B) — simpler on paper but hides the stretch work and the rules in one undivided block; see ADR-001.
