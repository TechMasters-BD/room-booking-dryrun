# Contract Summary — Room Booker

Sources: `unit-of-work.md` and `unit-of-work-dependency.md` (`aidlc/spaces/default/intents/261216-room-booking/inception/units-generation/`), `components.md` (`aidlc/spaces/default/intents/261216-room-booking/inception/domain-design/`), `requirements.md` (`aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/`), answers in `contract-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

## Contracts

| # | Provider Unit | Consumer | Mechanism | Owner |
|---|---|---|---|---|
| C1 | U1 `u1-skeleton` (health, rooms), extended by U2, U3, U4 | WebApp pages in U1–U4; External: deploy smoke check (U5, nginx on 8080) | Sync HTTP JSON under `/api` | Backend; each route owned by the unit that adds it |
| C2 | U1 `u1-skeleton` | U2, U3, U4 (through `db.py` only) | Shared database schema | U1; U2 owns the no-overlap guard |

The API is not public: its only outside consumer is the deploy smoke check. Identity is the trusted `X-User` header (no sign-in, accepted limitation in requirements).

## C1 — HTTP JSON API

Shared rules:
- Every error, including validation errors, is `{"detail": "<message>"}`. FastAPI's default 422 body is replaced by this shape.
- Times are ISO 8601 local office time without a zone, seconds `00`, for example `2026-12-21T10:15:00`. The end of a day is the next day at `00:00:00`.
- `X-User` is trimmed; a missing or blank value is 400 on every booking route. Owner matching is exact after trimming (case matters).
- `GET /api/rooms/available` is declared before `/api/rooms/{room_id}/...` routes; `room_id` is an integer.

```yaml
openapi: 3.0.3
info:
  title: Room Booker API
  version: "1"
paths:
  /api/health:
    get:
      summary: API is up (U1)
      responses:
        "200":
          description: ok
          content:
            application/json:
              schema: { type: object, required: [status], properties: { status: { type: string, enum: [ok] } } }
  /api/rooms:
    get:
      summary: List rooms by name (U1)
      responses:
        "200":
          description: rooms
          content:
            application/json:
              schema: { type: array, items: { $ref: "#/components/schemas/Room" } }
    post:
      summary: Create a room (U1)
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: "#/components/schemas/RoomCreate" }
      responses:
        "201": { description: created, content: { application/json: { schema: { $ref: "#/components/schemas/Room" } } } }
        "409": { $ref: "#/components/responses/Error" }
        "422": { $ref: "#/components/responses/Error" }
  /api/bookings:
    post:
      summary: Book a room (U2)
      parameters: [ { $ref: "#/components/parameters/XUser" } ]
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: "#/components/schemas/BookingCreate" }
      responses:
        "201": { description: booked, content: { application/json: { schema: { $ref: "#/components/schemas/Booking" } } } }
        "400": { $ref: "#/components/responses/Error" }
        "404": { $ref: "#/components/responses/Error" }
        "409": { $ref: "#/components/responses/Error" }
        "422": { $ref: "#/components/responses/Error" }
  /api/bookings/mine:
    get:
      summary: The caller's bookings, earliest start first (U3)
      parameters: [ { $ref: "#/components/parameters/XUser" } ]
      responses:
        "200": { description: bookings, content: { application/json: { schema: { type: array, items: { $ref: "#/components/schemas/Booking" } } } } }
        "400": { $ref: "#/components/responses/Error" }
  /api/bookings/{booking_id}:
    delete:
      summary: Cancel (delete) one of the caller's bookings (U3)
      parameters:
        - { $ref: "#/components/parameters/XUser" }
        - { name: booking_id, in: path, required: true, schema: { type: integer } }
      responses:
        "204": { description: cancelled }
        "400": { $ref: "#/components/responses/Error" }
        "403": { $ref: "#/components/responses/Error" }
        "404": { $ref: "#/components/responses/Error" }
  /api/rooms/available:
    get:
      summary: Rooms that fit a group and are free for a slot (U4)
      parameters:
        - { name: people, in: query, required: true, schema: { type: integer, minimum: 1 } }
        - { name: start, in: query, required: true, schema: { type: string, example: "2026-12-21T10:00:00" } }
        - { name: end, in: query, required: true, schema: { type: string, example: "2026-12-21T11:00:00" } }
      responses:
        "200": { description: rooms by name, content: { application/json: { schema: { type: array, items: { $ref: "#/components/schemas/Room" } } } } }
        "422": { $ref: "#/components/responses/Error" }
  /api/rooms/{room_id}/day:
    get:
      summary: Booked and free slots of a room for one day (U4)
      parameters:
        - { name: room_id, in: path, required: true, schema: { type: integer } }
        - { name: date, in: query, required: true, schema: { type: string, example: "2026-12-21" } }
      responses:
        "200": { description: slots in time order covering the whole day, content: { application/json: { schema: { type: array, items: { $ref: "#/components/schemas/Slot" } } } } }
        "404": { $ref: "#/components/responses/Error" }
        "422": { $ref: "#/components/responses/Error" }
components:
  parameters:
    XUser: { name: X-User, in: header, required: true, schema: { type: string, minLength: 1 } }
  responses:
    Error:
      description: error
      content:
        application/json:
          schema: { type: object, required: [detail], properties: { detail: { type: string } } }
  schemas:
    RoomCreate:
      type: object
      required: [name, capacity]
      properties: { name: { type: string, minLength: 1 }, capacity: { type: integer, minimum: 1 } }
    Room:
      type: object
      required: [id, name, capacity]
      properties: { id: { type: integer }, name: { type: string }, capacity: { type: integer } }
    BookingCreate:
      type: object
      required: [room_id, start, end]
      properties: { room_id: { type: integer }, start: { type: string }, end: { type: string } }
    Booking:
      type: object
      required: [id, room_id, room_name, user, start, end]
      properties:
        id: { type: integer }
        room_id: { type: integer }
        room_name: { type: string }
        user: { type: string }
        start: { type: string }
        end: { type: string }
    Slot:
      type: object
      required: [start, end, status]
      properties:
        start: { type: string }
        end: { type: string, description: "the day end is the next day at 00:00:00" }
        status: { type: string, enum: [free, booked] }
```

Messages the pages rely on: 409 on booking says the room is already booked ("That room is already booked at that time."); 409 on room create says the name is taken.

## C2 — Shared database schema

```yaml
shared-schema:
  owner: u1-skeleton
  access: only backend/roombooker/db.py reads or writes these tables
  database: SQLite file by default; PostgreSQL when DATABASE_URL is set
  tables:
    rooms:
      owner: u1-skeleton
      columns: [id, name, capacity]
      constraints: [primary key id, unique name, capacity >= 1]
    bookings:
      owner: u1-skeleton (table), u2-book-a-room (no-overlap guard)
      columns: [id, room_id, user_name, start_at, end_at]
      constraints:
        - primary key id
        - room_id references rooms(id)
        - end_at > start_at
        - no two rows for the same room_id overlap (start_at < other.end_at and other.start_at < end_at); touching is allowed
  changes: additive only, so an older build still runs against the current schema
```

The no-overlap guard is enforced by the database on both engines; the exact form (for example an exclusion constraint on PostgreSQL and a trigger on SQLite) is chosen in U2 Functional Design. The column is `user_name` in the table and `user` in the API.

## Contract ownership rules

- The unit that adds a route owns its spec above; U1 owns the shared rules (errors, times, X-User).
- Only additive changes: new routes, new optional fields. Consumers ignore unknown fields.
- A breaking change updates the backend, the frontend and this document in the same commit, with tests first; existing test assertions are never changed to make a test pass.
- The schema changes only by adding; U1 owns the tables, U2 owns the overlap guard.

## Open questions

| Contract | Question | Blocks |
|---|---|---|
| C2 | Exact no-overlap guard on SQLite (trigger) and PostgreSQL (exclusion constraint or trigger) | U2 |
| C1 | Clock used for "no past start" and whether start equal to now is allowed | U2 |
| C1 | Whether past or in-progress bookings can be cancelled | U3 |
