# Reliability Requirements — U1 `u1-skeleton`

Sources: `requirements.md` (NFR3, NFR4, NFR5), `rules.md` (BR1.6, BR3.2, BR3.3), team deployment practice, answers in `functional-design-questions.md` (Q1 = A, Q3 = A).

| ID | Requirement | Pass check |
|---|---|---|
| NFR5.1 | Rooms are stored in the `DATABASE_URL` database (SQLite file `backend/roombooker.db` by default) and survive an API restart | pytest opens a new connection to the same file and still finds the rooms |
| NFR5.2 | The API creates missing tables on start and never drops or alters existing ones, so an older build still runs on the current schema (rollback = redeploy previous `main`) | pytest starts twice on the same file without error |
| NFR5.3 | SQLite connections switch foreign keys on, so `bookings.room_id` must name a real room on both databases | pytest inserts a booking with an unknown room id and expects a refusal |
| NFR5.4 | A database that cannot be reached at start stops the API with one clear log line (fail fast); a database error during a request is a 500 `{"detail": ...}` | pytest for the request case; by hand for the start case |
| NFR3.1 | Booking times are stored as a timestamp without zone on PostgreSQL and fixed-width ISO text `YYYY-MM-DDTHH:MM:SS` on SQLite; the `bookings` table refuses `end_at <= start_at` | pytest inserts end before start and expects a refusal |
| NFR4.1 | `make verify` (ruff, backend tests, frontend tests, frontend build) passes before U1 lands on `main` | run at the checkpoint |

No availability target: one manually started laptop deploy, no SLA.
