# Requirements — Room Booker

Sources: the initial request ("Read docs/vision.md and build what it describes"), `docs/vision.md`,
`docs/technical-environment.md`, the affirmed team practices in
`aidlc/spaces/default/intents/261216-room-booking/inception/practices-discovery/team-practices.md`,
and the answers in `requirements-analysis-questions.md` (Q1–Q5, summary confirmed).

## Intent Analysis

- **Goal**: staff in one office can book a meeting room for a time slot, see their bookings, and see when rooms are free, from a simple web page. A room is never double-booked, even when two people book at the same moment. (vision)
- **Users**: office staff booking rooms for meetings of 2 to 20 people. No sign-in: the page asks for the user's name and sends it in an `X-User` header. (vision)
- **Type / scope / complexity**: new greenfield web app (FastAPI backend, React frontend, SQLite in development, PostgreSQL in the deploy); multi-component; standard complexity, with one hard correctness rule (no overlapping bookings under concurrency).
- **Depth**: Minimal (workshop).

## Functional Requirements

### FR1 Rooms
- **FR1.1 Create a room.** The system shall create a room from a name and a capacity via `POST /api/rooms`. Pass: a valid request returns 201 with the room (id, name, capacity). Fail cases: an empty name, or a capacity that is not a whole number of at least 1, returns 422; a name that already exists returns 409. *(vision; name uniqueness and capacity ≥ 1 are confirmed assumptions)*
- **FR1.2 List rooms.** The system shall list all rooms with name and capacity via `GET /api/rooms`. Pass: after creating two rooms, the list returns both; with none, it returns an empty list. *(vision)*

### FR2 Booking a room
- **FR2.1 Book a room.** The system shall book a room for the user named in `X-User`, for a start and end time, via `POST /api/bookings`. Pass: a valid request returns 201 with the booking (id, room, user, start, end). A room id that does not exist returns 404. *(vision)*
- **FR2.2 Quarter-hour times.** Start and end times shall fall on :00, :15, :30 or :45 (no seconds). Pass: 10:15–11:00 is accepted; 10:10–11:00 returns 422. *(Q2)*
- **FR2.3 Duration limits.** A booking shall end after it starts and last at most 2 hours. Pass: 10:00–12:00 is accepted; 10:00–12:15 returns 422; an end equal to or before the start returns 422. A booking may cross midnight (23:00–00:30 the next day is accepted). *(Q3; end-after-start and midnight are confirmed assumptions)*
- **FR2.4 No bookings in the past.** A booking whose start is before the current local office time shall be refused with 422. *(confirmed assumption)*
- **FR2.5 No double booking.** A booking that overlaps an existing booking of the same room shall be refused with 409 and the message that the room is already booked. Bookings that only touch (one ends at 11:00, the next starts at 11:00) do not overlap. Bookings of different rooms never conflict. *(vision)*
- **FR2.6 Any time of day.** Bookings are allowed at any time of day on any day; there are no business hours. *(Q1)*

### FR3 Your own bookings
- **FR3.1 See your bookings.** The system shall list the bookings of the user named in `X-User`, ordered by start time, via `GET /api/bookings/mine`. Pass: a user sees only their own bookings. *(vision)*
- **FR3.2 Cancel a booking.** The system shall let a user cancel one of their own bookings via `DELETE /api/bookings/{id}`. Pass: cancelling your own booking returns 204 and the slot becomes free; cancelling someone else's booking returns 403; an unknown id returns 404. *(vision; owner-only cancel is a confirmed assumption)*

### FR4 Identifying the user
- **FR4.1 X-User required.** Endpoints that create, list or cancel bookings shall require a non-empty `X-User` header; a missing or blank header returns 400. Room and health endpoints do not need it. *(vision, technical environment)*

### FR5 Health
- **FR5.1 Health route.** `GET /api/health` shall return 200 with `{"status": "ok"}`. *(technical environment)*

### FR6 Web pages
- **FR6.1 Name entry.** The page shall ask for the user's name, keep it for the session, and send it as `X-User` on every API call. *(vision)*
- **FR6.2 Rooms page.** A page lists rooms and has a form to create a room. *(vision)*
- **FR6.3 Book page.** A page has a form to book a room (room, date, start, end) and shows the new booking on success. *(vision)*
- **FR6.4 My bookings page.** A page lists the user's bookings with a Cancel button for each. *(vision)*
- **FR6.5 Error messages.** Every page shows the API's `detail` message when a request fails; a 409 on booking says clearly that the room is already booked. *(vision, technical environment)*
- **FR6.6 API badge.** The page shows "API connected" when `GET /api/health` answers, and "API not reachable" when it does not. *(technical environment)*

### FR7 Stretch goals (planned after the core)
- **FR7.1 Free times for a day.** The system shall show, for a given room and date, the booked slots and the free gaps between 00:00 and 24:00 of that day, via an API endpoint and a page. Pass: with one booking 10:00–11:00, the day shows free 00:00–10:00 and 11:00–24:00. *(vision stretch goal; Q5)*
- **FR7.2 Find a fitting room.** The system shall list the rooms whose capacity is at least a given group size and that have no booking overlapping a given start and end, via an API endpoint and a page. Pass: for a group of 8 at 10:00–11:00, a free 10-seat room is listed, while a 6-seat room and a booked 12-seat room are not. *(vision stretch goal; Q5)*

## Non-Functional Requirements

- **NFR1 Concurrency safety.** When two overlapping booking requests for the same room arrive at the same moment, exactly one succeeds and the other gets 409. The database enforces this (a constraint or an equivalent transactional guarantee) on both SQLite and PostgreSQL, not only a check in Python. Pass: a test that inserts two overlapping bookings directly, and a test that sends two concurrent requests, each leave exactly one booking stored. *(vision; project Mandated rule)*
- **NFR2 Error format.** Every error response is JSON `{"detail": "<message>"}`, including validation errors. Pass: each documented failure case above returns that shape. *(project Mandated rule)*
- **NFR3 Times.** All times are local office time as ISO 8601 strings without a time zone (for example `2026-12-18T10:15:00`). *(technical environment)*
- **NFR4 One check.** `make verify` (ruff, backend tests, frontend tests, frontend build) passes on every change that lands on `main`. *(team practices)*
- **NFR5 Persistence.** Rooms and bookings survive an API restart (SQLite file in development, PostgreSQL in the deploy, chosen by `DATABASE_URL`). *(technical environment)*

## Constraints

- Stack, layout and Makefile as in `docs/technical-environment.md`: Python 3.12+, FastAPI, standard-library `sqlite3`; React 18 with Vite in plain JavaScript; pytest, Vitest and Testing Library; ruff.
- Hard rules from the affirmed practices: plain SQL with a database constraint for the booking rule (no ORM); `httpx` only (no `requests`); plain CSS in `frontend/src/styles.css` (no CSS framework); no TypeScript; no Docker for local development; errors as `{"detail": ...}`; never change an existing test assertion.
- Tests first (TDD) for every behaviour. The walking skeleton is unit U1: the backend and frontend projects, the Makefile with `make verify`, the health route and badge, all database tables (rooms and bookings), the create and list rooms API, and the Rooms page.
- User-facing text is plain English (this app is not multilingual).

## Assumptions

Confirmed by the person at the summary checkpoint:
- A booking must end after it starts and cannot start in the past.
- Room capacity is a whole number from 1 upward; room names are unique.
- Only the user who made a booking (matched by the `X-User` name) can cancel it.
- A booking may cross midnight.

Not separately confirmed:
- `X-User` is trusted as given: anyone can type any name. This is acceptable because sign-in is out of scope in the vision; it is a known security limitation, not a control.
- Cancelling deletes the booking (no cancelled-status history is kept).

## Out of Scope

- Sign-in and authentication (vision)
- Recurring bookings, calendar sync, mobile apps (vision)
- Removing rooms, and so what happens to their bookings (Q4)
- Editing a room or a booking (not requested)
- Business hours (Q1: none)

## Open Questions

- None blocking. Functional Design for U1 decides how the no-overlap rule is enforced on both SQLite and PostgreSQL, and how the database-level test is written first.
