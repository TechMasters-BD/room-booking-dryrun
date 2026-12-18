# Tech Stack Decisions — U4 `u4-availability`

Sources: `functional-spec.md` (U4 Functional Design, reuse notes), `requirements.md` (constraints), team and project rules (FastAPI, stdlib `sqlite3`, psycopg on PostgreSQL only, plain SQL in `db.py`, React + Vite in plain JavaScript, plain CSS, pytest + httpx, Vitest + Testing Library, ruff).

| Decision | Choice | Why | Alternative rejected |
|---|---|---|---|
| New dependencies | None | Day slots and room search are a few comparisons on data the app already reads | A calendar or date library: not needed for naive local dates |
| Where the slot logic lives | A pure function in the backend (bookings clipped and gaps filled), tested without a database | Easy to test every edge (midnight, touching) first, as the team works tests-first | Building slots in SQL: harder to read and to test on both databases |
| Time rules for the finder | The same U2 function as `POST /api/bookings` | One set of messages and order (BR10.2) | A copy of the rules: would drift |
| Database access | Two new plain-SQL reads in `db.py` | Project rule: only `db.py` talks to the database, no ORM | — |
| Frontend | Two new page components and their tests; shared date and time controls with the Book page | Matches M5/M6 and the interaction spec | A UI kit: forbidden by project rule |
