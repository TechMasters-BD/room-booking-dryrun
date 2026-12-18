# Units of Work — Room Booker

Sources: `requirements.md` (`aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`, FR1–FR7, NFR1–NFR5), `aidlc/spaces/default/intents/261216-room-booking/inception/domain-design/components.md`, `decisions.md` (ADR-001 to ADR-004), `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md` and `interaction-spec.md`, team practices (walking skeleton U1), answers in `units-generation-questions.md` (Q1 = A vertical slices, Q2 = A separate packaging unit).

All units live in this one repository (`backend/`, `frontend/`, root files). Deployment model for every unit: shared — one backend (FastAPI) and one frontend (React + Vite, served by nginx in the deploy) run together; units add code to them rather than deploying alone.

| Unit ID | Directory | Kind | Complexity | Components |
|---|---|---|---|---|
| U1 | `u1-skeleton` | service | M | Health, Rooms, WebApp shell |
| U2 | `u2-book-a-room` | service | L | Bookings, WebApp |
| U3 | `u3-my-bookings` | service | S | Bookings, WebApp |
| U4 | `u4-availability` | service | M | Availability, WebApp |
| U5 | `u5-packaging` | packaging | S | — (build and deploy files) |

## U1 `u1-skeleton` — Walking skeleton

- **Description**: the smallest working end-to-end slice, exactly as the team defined it.
- **Responsibilities**:
  - Backend project `backend/` (`pyproject.toml` with ruff config, `roombooker/api.py`, `roombooker/db.py`) and frontend project `frontend/` (Vite, React, Vitest, `src/styles.css`, `vite.config.js` proxying `/api` to `:8000`).
  - `Makefile` with `setup`, `backend`, `frontend`, `test` and `verify` (ruff, backend tests, frontend tests, frontend build).
  - `GET /api/health` returning `{"status": "ok"}` (Health) and the ApiBadge with "Checking API" / "API connected" / "API not reachable" (mockup M0).
  - Database setup chosen by `DATABASE_URL` (SQLite file by default, PostgreSQL in the deploy) and both tables: `rooms` (unique name) and `bookings` (id, room_id, user_name, start, end).
  - `POST /api/rooms` and `GET /api/rooms` with JSON `{"detail": ...}` errors (Rooms).
  - Top bar (M0) and the Rooms page with RoomForm (M2).
- **Boundaries**: no booking endpoints, no name entry; the top bar shows only the links whose pages exist.
- **Notes**: `make verify` must pass at the U1 checkpoint (team practice). Tests first.

## U2 `u2-book-a-room` — Book a room

- **Responsibilities**:
  - `POST /api/bookings` with the X-User check (400), unknown room (404), the pure time-rules module (422) and the 409 "room is already booked" (Bookings, ADR-002).
  - The no-overlap database constraint on `bookings`, for SQLite and PostgreSQL, added additively to the U1 table; tests insert two overlapping rows and expect the second to be refused.
  - "Who are you?" NameGate (M1), the X-User header on every call, the name and "Change" link in the top bar.
  - Book page with BookingForm (M3): quarter-hour selects, start and end date-time, success and error states.
- **Notes**: concurrency test (NFR1) runs against the database, not a Python check.

## U3 `u3-my-bookings` — My bookings

- **Responsibilities**:
  - `GET /api/bookings/mine` (own bookings by start time, 400 without X-User).
  - `DELETE /api/bookings/{id}` (204; 403 for someone else's; 404 unknown).
  - My bookings page (M4) with BookingRow and the inline "Cancel this booking?" confirm.

## U4 `u4-availability` — Availability (stretch, Should Have)

- **Responsibilities**:
  - Day slots endpoint (FR7.1) and the Day view page (M5, DaySlots).
  - Find a room endpoint (FR7.2) and the Find a room page (M6, RoomFinder) handing the chosen room to the Book flow.
- **Notes**: read-only (ADR-003); reuses the Bookings time rules.

## U5 `u5-packaging` — Packaging and CI

- **Responsibilities**:
  - `backend/Dockerfile` and `frontend/Dockerfile` (frontend built and served by nginx on port 8080, proxying `/api` to the API).
  - `docker-compose.yml` with PostgreSQL, the API (given `DATABASE_URL`) and nginx; secrets from environment variables, never in the file.
  - GitHub Actions workflow running `make verify` and building both images on every push.
  - The deploy smoke check: `GET /api/health` through nginx on 8080 and the "API connected" badge.
- **Notes**: Docker is for the deploy only, never for local development (project rule). A person runs the deploy and pushes; never the AI.
