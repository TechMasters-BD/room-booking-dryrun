# Business Rules — U1 `u1-skeleton`

Sources: `requirements.md` (FR1.1, FR1.2, FR5.1, FR6.2, FR6.5, FR6.6, NFR2, NFR3, NFR5), `stories.md` (US1.1, US1.2, US5.1), `contract-summary.md` (C1 shared rules, C2), `mockups.md` (M0, M2), answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

```yaml
rules:
  - id: BR1.1
    statement: A room name is required
    category: validation
    applies_to: POST /api/rooms
    trigger: create room
    logic: IF the name is missing, not text, or empty after trimming spaces THEN refuse
    violation: 422 {"detail": "Room name is required."}
    source: FR1.1

  - id: BR1.2
    statement: Capacity is a whole number of at least 1
    category: validation
    applies_to: POST /api/rooms
    trigger: create room
    logic: IF capacity is missing, not a JSON whole number (true/false, 2.5 and "8" do not count), or below 1 THEN refuse
    violation: 422 {"detail": "Capacity must be a whole number of at least 1."}
    source: FR1.1

  - id: BR1.3
    statement: Room names are unique ignoring case
    category: constraint
    applies_to: rooms table, POST /api/rooms
    trigger: create room
    logic: IF another room has the same trimmed name ignoring upper and lower case THEN refuse; the database refuses it, not only a lookup before inserting
    violation: 409 {"detail": "A room with that name already exists."}
    source: FR1.1

  - id: BR1.4
    statement: A created room is returned with its id
    category: policy
    applies_to: POST /api/rooms
    trigger: create room passes BR1.1 to BR1.3
    logic: store the trimmed name and capacity THEN answer 201 with id, name, capacity
    violation: none
    source: FR1.1

  - id: BR1.5
    statement: Rooms are listed sorted by name
    category: policy
    applies_to: GET /api/rooms
    trigger: list rooms
    logic: return every room as id, name, capacity, sorted by name ignoring case; with no rooms return an empty list
    violation: none
    source: FR1.2

  - id: BR1.6
    statement: Rooms survive a restart
    category: constraint
    applies_to: rooms and bookings tables
    trigger: API start
    logic: data lives in the database chosen by DATABASE_URL (a SQLite file by default, PostgreSQL when set), never in memory
    violation: none
    source: NFR5

  - id: BR1.7
    statement: The Rooms page shows the API message and keeps what was typed
    category: policy
    applies_to: Rooms page (M2)
    trigger: create room answers 4xx or the list cannot load
    logic: IF the create call fails THEN show its detail text below the form and keep the inputs; IF the list call fails THEN show "Could not load rooms."; IF there are no rooms THEN show "No rooms yet. Add the first one below."; on success clear the form, add the room to the list and show "Room <name> added."
    violation: none
    source: FR6.2, FR6.5

  - id: BR2.1
    statement: The health route answers without the database
    category: policy
    applies_to: GET /api/health
    trigger: request
    logic: always answer 200 {"status": "ok"}; never read the database (shallow check, ADR-004)
    violation: none
    source: FR5.1

  - id: BR2.2
    statement: The badge shows whether the API answers
    category: policy
    applies_to: ApiBadge (M0)
    trigger: page load (once)
    logic: show "Checking API" until the health call ends; IF it answers 200 with status "ok" THEN "API connected" ELSE (network failure, non-200, other body) "API not reachable"
    violation: none
    source: FR6.6

  - id: BR3.1
    statement: Every error is JSON with a detail message
    category: policy
    applies_to: every /api route
    trigger: any error response
    logic: 4xx and 5xx bodies are {"detail": "<message>"}; request-shape errors (bad JSON, missing fields) are 422 in this shape, never the framework default list; an unexpected failure is 500 {"detail": "Something went wrong."} with the cause logged, never shown
    violation: n/a
    source: NFR2

  - id: BR3.2
    statement: Tables are created when missing, and only ever added to
    category: constraint
    applies_to: database setup
    trigger: API start
    logic: create the rooms and bookings tables (with their keys, checks and unique rule) if they do not exist; never drop or alter existing columns; later units add only new tables, indexes, checks or triggers
    violation: none
    source: NFR5

  - id: BR3.3
    statement: Booking times are stored in a sortable local form
    category: constraint
    applies_to: bookings.start_at, bookings.end_at
    trigger: table creation
    logic: on PostgreSQL a timestamp without time zone; on SQLite fixed-width text YYYY-MM-DDTHH:MM:SS, so text order equals time order; the API always reads and writes ISO 8601 text without a zone, seconds 00
    violation: none
    source: NFR3
```

## Summary

| ID | Rule | Category | Answer when broken |
|---|---|---|---|
| BR1.1 | Name required (after trimming) | validation | 422 |
| BR1.2 | Capacity whole number ≥ 1 | validation | 422 |
| BR1.3 | Name unique ignoring case (database) | constraint | 409 |
| BR1.4 | Create returns 201 with the room | policy | — |
| BR1.5 | List sorted by name; empty list allowed | policy | — |
| BR1.6 | Data in the `DATABASE_URL` database | constraint | — |
| BR1.7 | Rooms page messages and kept inputs | policy | — |
| BR2.1 | Health 200 without the database | policy | — |
| BR2.2 | Badge: checking, connected, not reachable | policy | — |
| BR3.1 | Every error is `{"detail": ...}` | policy | — |
| BR3.2 | Create tables if missing; additive only | constraint | — |
| BR3.3 | Time storage per database | constraint | — |

Check order on `POST /api/rooms`: request shape and BR1.1, BR1.2 first (422), then BR1.3 (409).
