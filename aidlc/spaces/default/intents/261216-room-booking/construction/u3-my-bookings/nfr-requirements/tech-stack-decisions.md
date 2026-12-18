# Tech Stack Decisions — U3 `u3-my-bookings`

Sources: `functional-spec.md` (U3 Functional Design), `requirements.md`, `contract-summary.md`, team and project rules (`team.md`, `project.md`), the U1/U2 code as built.

No new libraries. U3 uses what U1 and U2 already pinned:

| Part | Choice |
|---|---|
| API | FastAPI routes in `backend/roombooker/api.py`; path id read as `str` and checked in `bookings.py` |
| Database | plain SQL in `backend/roombooker/db.py` only; U2's `write()` transaction; sqlite3 and psycopg |
| Frontend | React 18, plain JavaScript; `MyBookingsPage.jsx`, `BookingRow.jsx`; `api.js` with `fetch` |
| Tests | pytest + httpx test client; Vitest + Testing Library |
