# Architecture Decisions — Room Booker

Status of all ADRs: Accepted, 2026-12-18 (answers in `domain-design-questions.md`).

## ADR-001: Four backend building blocks plus the Web App

- **Context** — Two entities (Room, Booking), a core scope and two stretch goals, one small mob team, and a fixed file layout (routes in `api.py`, SQL only in `db.py`). The walking skeleton U1 needs health, rooms and the Rooms page before bookings exist.
- **Decision** — Split the backend into Rooms, Bookings, Availability and Health, with the WebApp on the front end. Each block is a group of routes, SQL functions over its own table, and (for Bookings) a rules module, all inside the fixed files.
- **Consequences** — Positive: units can follow the blocks (skeleton = Health + Rooms + WebApp shell); the stretch Availability block can be added or dropped alone; table ownership is clear. Negative: four names for code that lives in two backend files, so the split is kept by convention and review rather than by module boundaries.
- **Alternatives Rejected** — One Booking API block (Q1 = B): fewer names, but mixes stretch and core work and gives no unit boundary for the skeleton. Separate Python packages per block: clearer boundaries but breaks the team rule that all routes live in `api.py`.

## ADR-002: Booking time rules in a pure module; overlap enforced by the database

- **Context** — Project rules: the database itself must refuse overlapping bookings on SQLite and PostgreSQL, using plain SQL and no ORM; tests come first. Time rules (quarter hour, at most 2 hours, end after start, no past start) need many small test cases.
- **Decision** — A pure-Python rules module in Bookings checks the time rules with no database and is unit-tested directly. The database constraint on the bookings table has the final word on overlap; when it refuses an insert, Bookings returns 409 "room is already booked". The exact constraint per database is chosen in Functional Design.
- **Consequences** — Positive: fast tests for every time rule; concurrency is safe because the database decides (NFR1); one place to change rules. Negative: the overlap constraint must be written twice (SQLite and PostgreSQL) and tested on both; a refusal must be told apart from other database errors.
- **Alternatives Rejected** — Checks inside route handlers (Q2 = B): harder to test without HTTP and the database. A Python pre-check of overlap only: breaks the project rule and fails under concurrent requests.

## ADR-003: Availability reads through Rooms and Bookings and owns no data

- **Context** — The stretch day view and room finder only read rooms and bookings.
- **Decision** — Availability owns no table; it reads rooms and bookings through their owners' `db.py` functions and reuses the Bookings time rules for search input.
- **Consequences** — Positive: no duplicated data, nothing to keep in sync, no risk to booking writes. Negative: Availability depends on two blocks, so changes to their read functions can affect it.
- **Alternatives Rejected** — A precomputed free-slot table: needless sync work at this size. Putting the views inside Bookings: mixes stretch scope into the core block.

## ADR-004: Health is a shallow check

- **Context** — The badge must say whether the page can reach the API (FR6.6); the deploy smoke check uses the same route.
- **Decision** — `GET /api/health` returns `{"status": "ok"}` without touching the database.
- **Consequences** — Positive: works in the skeleton before any table exists; cheap. Negative: a database outage is not shown by the badge; it shows up as errors on the pages instead.
- **Alternatives Rejected** — A deep check that queries the database: more accurate, but couples the badge to the database and changes the response the team already fixed in the technical environment.

Security note for all ADRs: identity is the trusted `X-User` header with no sign-in (vision, out of scope); this is a known limitation accepted in requirements. Errors never expose stack traces, only `{"detail": ...}`.
