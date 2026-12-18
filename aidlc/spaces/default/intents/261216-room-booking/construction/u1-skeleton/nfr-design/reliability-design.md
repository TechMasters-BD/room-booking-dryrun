# Reliability Design — U1 `u1-skeleton`

Sources: `reliability-requirements.md` (U1 NFR Requirements), `rules.md` (BR1.6, BR3.2, BR3.3), `contract-summary.md` (C2), answers in `nfr-design-questions.md` (Q1 = A, Q2 = A).

## Database choice (NFR5.1)

`DATABASE_URL` unset → SQLite file `backend/roombooker.db` (path can be overridden for tests). Set to a `postgresql://` URL → PostgreSQL through psycopg. Any other value stops the API at start with "DATABASE_URL must be a postgresql:// URL or unset."

## Connections (Q1 = A, NFR5.3)

One connection per request, opened by a helper in `db.py` and closed after the request, committing on success and rolling back on error. Every SQLite connection runs `PRAGMA foreign_keys = ON`.

## Schema steps (Q2 = A, NFR5.2)

- Table `schema_version (version integer)`.
- `db.py` holds an ordered list of steps. On start, in one transaction, the API runs each step above the stored version and stores the new version.
- Steps only add: tables, columns with defaults, indexes, checks, triggers, constraints. Nothing is dropped or renamed, so the previous build still runs against the current schema (rollback by redeploying the previous `main`).
- Step 1 (U1):
  - `rooms (id, name, name_key, capacity)` — primary key `id`, unique index on `name_key`, check `capacity` between 1 and 1000
  - `bookings (id, room_id, user_name, start_at, end_at)` — primary key `id`, `room_id` references `rooms(id)`, check `end_at > start_at`; `start_at`/`end_at` are timestamp without time zone on PostgreSQL and text `YYYY-MM-DDTHH:MM:SS` on SQLite (NFR3.1)
- Step 2 is reserved for U2's no-overlap guard (trigger on SQLite, exclusion constraint on PostgreSQL).
- Two API processes starting at once on PostgreSQL: the step transaction takes a lock on `schema_version` first, so only one runs each step.

## Failure behaviour (NFR5.4)

| Failure | Behaviour |
|---|---|
| Database unreachable at start | API exits with one log line naming the problem (not the URL) |
| Database error during a request | rolled back; 500 `{"detail": "Something went wrong."}`; traceback in the log |
| Unique `name_key` refused | 409 (expected, not an error log) |

No retries or circuit breakers: one local database; a failure is shown, not hidden.

## Check (NFR4.1)

`make verify` runs ruff, pytest, Vitest and the Vite build; it must pass at the U1 checkpoint.
