# Logical Components — U2 `u2-book-a-room`

Sources: `components.md` (Bookings, WebApp), U1 `logical-components.md`, the design files in this folder.

| Component | File | New or changed | Responsibility |
|---|---|---|---|
| Booking rules | `backend/roombooker/bookings.py` | new | pure: `caller_name()`, `clean_booking(body, now)`, `CallerNameError`, `BookingInputError` |
| Database | `backend/roombooker/db.py` | changed | schema step 2 (both engines, SQLite pre-check), `migrate()` accepts a function in a step, `write()` transaction helper, `create_booking()`, `RoomNotFound`, `BookingOverlap`, `_is_overlap()` |
| API | `backend/roombooker/api.py` | changed | `POST /api/bookings`; handlers for the four new exceptions |
| PostgreSQL check | `backend/scripts/pg_overlap_check.py` | new | U5 hand check of the guard and concurrency on PostgreSQL (uses httpx-free direct db calls and threads) |
| Name store | `frontend/src/name.js` | new | read and write `sessionStorage` `roombooker.name` |
| API client | `frontend/src/api.js` | changed | `X-User` on every call; `createBooking()` |
| NameGate | `frontend/src/components/NameGate.jsx` | new | M1 |
| TopBar | `frontend/src/components/TopBar.jsx` | changed | name, Change link, Book link |
| BookingForm | `frontend/src/components/BookingForm.jsx` | new | M3 form |
| BookPage | `frontend/src/pages/BookPage.jsx` | new | loads rooms, states, messages |
| App | `frontend/src/App.jsx` | changed | holds the name, shows NameGate, routes Rooms / Book |
| Styles | `frontend/src/styles.css` | changed | NameGate and BookingForm styles |

Only `db.py` talks to the database; all routes stay in `api.py` under `/api`. No new table, column or library; the step-2 index and triggers are part of the guard C2 gives U2.
