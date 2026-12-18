# NFR Requirements Questions — U1 `u1-skeleton`

Sources: `functional-spec.md` and `rules.md` (U1), `requirements.md` (NFR1–NFR5), `contract-summary.md`, team and project rules.

Already settled: the stack (Python 3.12+, FastAPI, stdlib `sqlite3`, React 18 + Vite in plain JS, pytest + httpx, Vitest, ruff), `{"detail": ...}` errors, data in the `DATABASE_URL` database, no sign-in (trusted `X-User`, not used in U1), secrets only from environment variables. One office, a handful of people.

## Q1. [Architect] How fast is fast enough

A. On the mob laptop with a few hundred rooms: each U1 API call answers in under 200 ms at the 95th percentile, and the Rooms page shows data within 1 second; checked by hand, no load test (Recommended)
B. Add an automated timing test in `make verify` for the same targets
C. No speed target for this workshop app
X. Other (please specify)

[Answer]: A

## Q2. [Architect] Limits on what people can type for a room

A. Name at most 100 characters after trimming; capacity at most 1000; larger values are 422 with a clear message, so nothing reaches the database as a 500 (Recommended)
B. No limits beyond the existing rules
X. Other (please specify)

[Answer]: A

## Q3. [Architect] What the API writes to its log

A. One line per request on standard output (method, path, status, time taken) plus the full error for any 500; never request bodies, names typed in `X-User`, or `DATABASE_URL` (Recommended)
B. Only errors
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Speed: each U1 API call under 200 ms at the 95th percentile on the mob laptop with a few hundred rooms; the Rooms page shows data within 1 second; checked by hand
- Input limits: room name 1 to 100 characters after trimming; capacity 1 to 1000; anything else is 422 with a clear message
- Logging: one line per request on standard output (method, path, status, time taken) and the full error for any 500; never bodies, `X-User` names or `DATABASE_URL`
- Everything else follows what is already settled: the fixed stack, `{"detail": ...}` errors, data in the `DATABASE_URL` database, secrets only from environment variables, SQLite foreign keys switched on for every connection

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
