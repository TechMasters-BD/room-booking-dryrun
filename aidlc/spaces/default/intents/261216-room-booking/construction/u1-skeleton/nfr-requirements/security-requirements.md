# Security Requirements — U1 `u1-skeleton`

Sources: `functional-spec.md` and `rules.md` (U1), `requirements.md` (NFR2, assumptions), `contract-summary.md` (C1), construction phase rules, answers in `nfr-requirements-questions.md` (Q2 = A, Q3 = A).

## Context

No sign-in (out of scope in the vision). U1 routes (health, rooms) need no identity. `X-User` is trusted as typed and arrives in U2; this is an accepted limitation, not a control. The app runs on one office laptop: in development on localhost, in the deploy behind nginx on port 8080.

| ID | Requirement | Pass check |
|---|---|---|
| NFR2.1 | Every error body is `{"detail": "<message>"}`, including 422 request-shape errors, 404 and 405 from unknown routes or methods, and 500 | pytest checks the body shape for 422, 404 and 500 |
| NFR2.2 | A 500 never shows the cause (no stack trace, SQL or file path) to the caller: `{"detail": "Something went wrong."}` | pytest forces a failure and checks the body |
| S1.1 | Room name 1 to 100 characters after trimming; longer is 422 "Room name must be at most 100 characters." | pytest |
| S1.2 | Capacity a JSON whole number from 1 to 1000; `true`, `false`, `2.5`, `"8"`, `0` and `1001` are 422 | pytest |
| S1.3 | All SQL uses bound parameters; no string-built SQL with user values | code review at Code Generation |
| S1.4 | No secret in any file: `DATABASE_URL` and the PostgreSQL password come only from environment variables; the SQLite file and any `.env` are git-ignored | review plus `.gitignore` |
| S1.5 | The page shows text with React's normal escaping (no raw HTML from the API) | code review |
| S1.6 | Logs never contain request bodies, `X-User` values or `DATABASE_URL` | code review |
| S1.7 | No CORS opening: the browser calls `/api` on the same origin (Vite proxy in development, nginx in the deploy) | no CORS middleware in `api.py` |

## Threats considered

| Threat | Handling |
|---|---|
| SQL injection through room name | bound parameters (S1.3) |
| Script injection through room name | React escaping (S1.5) |
| Oversized input filling the database | limits S1.1, S1.2 |
| Leaking internals in errors | NFR2.2 |
| Anyone can create rooms | accepted: one office, no sign-in (vision) |
