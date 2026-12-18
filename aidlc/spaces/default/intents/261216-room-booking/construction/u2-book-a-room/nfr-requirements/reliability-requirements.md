# Reliability Requirements — U2 `u2-book-a-room`

Sources: `requirements.md` (NFR1, NFR3, NFR4, NFR5), `contract-summary.md` (C2: U2 owns the guard; schema changes only by adding), U2 `rules.md` (BR4.8, BR4.11), U1 `reliability-requirements.md` (NFR5.1–5.4), functional design review (SQLite locking), answers in `nfr-requirements-questions.md` (Q1 = A, Q2 = A).

| ID | Requirement | Pass check |
|---|---|---|
| NFR1.6 | The database refuses an overlapping row on both engines even when inserted directly, bypassing the API | pytest on SQLite (direct insert and direct update refused); by hand on PostgreSQL in U5 |
| NFR1.7 | Under concurrent booking on SQLite, a waiting writer never fails with "database is locked": the booking insert takes the write lock at the start of its transaction and waits up to 5 seconds for it | covered by the NFR1.4 test (no 500 in 20 rounds) |
| NFR5.6 | The guard is added as schema step 2, once, in one transaction, without changing step 1; a database at version 1 is upgraded on start, and U1's build still runs on a version-2 database | pytest: a version-1 file upgrades to 2; starting twice is harmless |
| NFR5.7 | If step 2 cannot be applied (for example rows already overlap, or `btree_gist` cannot be created), the API stops at start with one clear log line and the version stays 1 | pytest for SQLite with an overlapping pair; by hand on PostgreSQL |
| NFR3.2 | "Now" for BR4.8 is the API machine's local time; in development the laptop's zone, in the Compose deploy the laptop's zone passed to the API container as `TZ` (U5 sets it) | pytest with a fixed clock; U5 checks `TZ` in the Compose file |
| NFR3.3 | Times are stored and returned in fixed width `YYYY-MM-DDTHH:MM:SS`, so SQLite text comparison orders them correctly; `10:00` and `10:00:00` input both store as `10:00:00` | pytest reads the row back |
| NFR4.2 | `make verify` passes before U2 lands on `main` | the U2 checkpoint |
