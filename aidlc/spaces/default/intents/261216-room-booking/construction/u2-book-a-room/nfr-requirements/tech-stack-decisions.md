# Tech Stack Decisions — U2 `u2-book-a-room`

Sources: `docs/technical-environment.md`, project rules (`project.md`: plain SQL, no ORM for the booking rule, database-enforced no-overlap, httpx only, plain JavaScript and CSS), U1 `tech-stack-decisions.md`, U2 `functional-design-questions.md` (Q1 = A), `nfr-requirements-questions.md` (Q1 = A, Q2 = A).

U2 adds no new library. Everything below uses what U1 pinned.

| Decision | Choice | Why |
|---|---|---|
| Overlap guard, PostgreSQL | Exclusion constraint on `room_id` (=) and `tsrange(start_at, end_at, '[)')` (&&), with the `btree_gist` extension | the database refuses overlaps itself, atomically, under concurrency; `[)` lets touching bookings pass (project Mandated rule) |
| Overlap guard, SQLite | `BEFORE INSERT` and `BEFORE UPDATE` triggers that `RAISE(ABORT, 'booking overlaps')`, plus an index on `(room_id, start_at)` | SQLite has no exclusion constraints; with one writer at a time the trigger cannot race |
| Recognising the refusal | PostgreSQL sqlstate `23P01` (exclusion violation); SQLite `IntegrityError` whose message is the trigger's fixed text | only that refusal becomes 409; everything else is 500 |
| Transactions | the booking insert opens its SQLite transaction with `BEGIN IMMEDIATE` and a 5-second busy timeout | avoids "database is locked" under concurrent writes (review finding) |
| Time parsing | Python standard library `datetime` (no extra package) | strict calendar check, fixed-width output |
| Clock | Python `datetime.now()` (local time), passed in as a function so tests can fix it | NFR3.2 |
| Concurrency test | `threading` in pytest against the real API app and a temporary SQLite file | NFR1.4 |
| Frontend | React 18, plain JS, `sessionStorage` for the name; tests with Vitest and Testing Library | as U1 |
