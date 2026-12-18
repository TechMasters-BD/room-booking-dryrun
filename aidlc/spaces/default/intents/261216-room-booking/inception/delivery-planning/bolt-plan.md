# Bolt Plan — Room Booker

A **Bolt** is one build pass over one piece of the work, ending in something that runs. Here each Bolt is exactly one unit of work from `unit-of-work.md` (`aidlc/spaces/default/intents/261216-room-booking/inception/units-generation/`). Requirements come from `requirements.md` (FR1–FR7, NFR1–NFR5), building blocks from `components.md`, stories from `stories.md`, screens from `mockups.md`, routes from `contract-summary.md`. Answers: `delivery-planning-questions.md` (Q1 = A, Q2 = A, Q3 = A).

Way of working (team practice): one Bolt at a time on the mob laptop, tests first for every behaviour, each Bolt committed as one squash commit on `main`; a person pushes. `make verify` (ruff, backend tests, frontend tests, frontend build) is the check for every Bolt.

## B1 — U1 `u1-skeleton` (walking skeleton)

The **walking skeleton** is the thinnest slice that runs end to end through every layer.

- **Units**: U1
- **Stories**: US1.1, US1.2, US5.1
- **Definition of Done**: backend and frontend projects exist; `make setup`, `make backend`, `make frontend` work; `GET /api/health` returns `{"status": "ok"}`; both tables exist on SQLite (and the code reads `DATABASE_URL`); create and list rooms work with `{"detail": ...}` errors; the Rooms page and the "API connected" badge work through the Vite proxy; `make verify` passes; the team approves the checkpoint.
- **Confidence hypothesis**: the stack (FastAPI + stdlib sqlite3 + React/Vite + Makefile) hangs together and the test-first loop is fast on the mob laptop.
- **Expected demo**: run `make backend` and `make frontend`, open the page, see "API connected", add room "Atlas" (8), see it listed, try "Atlas" again and see the "name taken" message; run `make verify` green.

## B2 — U2 `u2-book-a-room`

- **Units**: U2
- **Stories**: US2.1, US2.2, US2.3
- **Definition of Done**: the database refuses an overlapping insert (test written first, before any API code); the time-rules module covers quarter hour, 2 hours, end after start, no past start; `POST /api/bookings` returns 201/400/404/409/422 as in C1; two simultaneous overlapping requests give one 201 and one 409; NameGate and the X-User header work; the Book page books and shows the clear "already booked" message; `make verify` passes.
- **Confidence hypothesis**: the database itself guarantees no double booking, and the 409 message reaches the page.
- **Expected demo**: enter name "Sam", book Atlas 10:00–11:00, try 10:30–11:30 and see "That room is already booked at that time.", book 11:00–12:00 successfully.

## B3 — U3 `u3-my-bookings`

- **Units**: U3
- **Stories**: US3.1, US3.2
- **Definition of Done**: `GET /api/bookings/mine` and `DELETE /api/bookings/{id}` behave as in C1 (204, 403, 404, 400); the My bookings page lists own bookings earliest first with the inline "Cancel this booking?" confirm; `make verify` passes.
- **Confidence hypothesis**: ownership by trimmed, exact `X-User` is enough for this office.
- **Expected demo**: Sam sees only their bookings, cancels one, and the slot can be booked again; Alex cannot cancel Sam's booking.

## B4 — U5 `u5-packaging`

- **Units**: U5
- **Stories**: US5.1 (deploy smoke check)
- **Definition of Done**: both Dockerfiles build; `docker compose up` runs PostgreSQL, the API and nginx on 8080; the overlap tests also pass against PostgreSQL; the GitHub Actions workflow runs `make verify` and builds both images; no secret is written in any file.
- **Confidence hypothesis**: the same code runs on PostgreSQL in the deploy, with the overlap guard holding there too.
- **Expected demo**: `docker compose up`, open `http://localhost:8080`, see "API connected", book a room, try an overlapping booking and get the 409.

## B5 — U4 `u4-availability` (stretch, Should Have)

- **Units**: U4
- **Stories**: US4.1, US4.2
- **Definition of Done**: day slots and room finder endpoints as in C1; Day view and Find a room pages; `make verify` passes.
- **Confidence hypothesis**: Sam finds a free fitting room without trial and error.
- **Expected demo**: Atlas booked 10:00–11:00 shows free 00:00–10:00 and 11:00–next day 00:00; searching 8 people at 10:00–11:00 lists only rooms that fit and are free.
- **Note**: may be dropped if time runs out; nothing else depends on it.

## Sequence

```mermaid
graph LR
  B1[B1 U1 skeleton] --> B2[B2 U2 book a room] --> B3[B3 U3 my bookings] --> B4[B4 U5 packaging] --> B5[B5 U4 availability]
```

Text alternative: B1, then B2, then B3, then B4, then B5, one after another.

The build itself follows the unit dependencies in `unit-of-work-dependency.md`; this order is the team's chosen path through them and keeps every dependency (U2 and U5 after U1; U3 and U4 after U2).
