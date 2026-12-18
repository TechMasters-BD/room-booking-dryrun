# Infrastructure Specification — U3 `u3-my-bookings`

Sources: `performance-design.md`, `security-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md` (U3 NFR Design) and its review (1 Major, 3 Minor); `functional-spec.md` (U3 Functional Design); `components.md`; `contract-summary.md`; U5's packaging as built (`docker-compose.yml`, `frontend/nginx.conf`, `.github/workflows/ci.yml`).

U3 adds no service, port, image or setting. It runs inside U5's deploy as it is:

| Need | Where it is met |
|---|---|
| `GET /api/bookings/mine`, `DELETE /api/bookings/{id}` reach the API | nginx already forwards every `/api/` path and method to `api:8000` |
| `/my-bookings` page loads on refresh | nginx `try_files $uri /index.html` (U5) |
| Schema step 3 (index `bookings_user_end`) | runs by itself when the API starts (`migrate()`), on SQLite and PostgreSQL; the Compose database user may create indexes |
| PostgreSQL proof of the cancel race | the CI `postgres` job runs `backend/scripts/pg_overlap_check.py`; U3 adds a double-cancel round to that script (U5 owns the job, U3 owns the new round; the job needs no change) |
| Rollback | older builds run on schema version 3 with U2's warning; the index changes nothing they read |

## Schema step 3 and existing tests (NFR Design review Major)

Adding step 3 moves the latest schema version from 2 to 3. Two existing U2 assertions in `backend/tests/test_booking_db.py` (lines 60 and 77) expect the literal `[2]`. The team rule forbids changing an assertion just to make a test pass, so this is put to the person in Code Generation before the build: either they agree those two assertions move to `[len(db.STEPS)]` (as they did for U1's), or the index is left out and the list query scans (fine at 5,000 bookings).
