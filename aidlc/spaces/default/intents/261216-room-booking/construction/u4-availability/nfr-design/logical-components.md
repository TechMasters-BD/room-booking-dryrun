# Logical Components — U4 `u4-availability`

Sources: `functional-spec.md` (W1–W4), `components.md` (Availability depends on Rooms and Bookings), `performance-design.md`, `security-design.md`, `reliability-design.md`, `tech-stack-decisions.md`.

| Component | Where | Does | Failure domain |
|---|---|---|---|
| availability (pure) | `backend/roombooker/availability.py` (new) | `day_window(date_text)`, `whole_number(text)`, `day_slots(bookings, day_start, day_end)` | none (no I/O) |
| booking rules (reused) | `backend/roombooker/bookings.py` | public `parse_date_time`, `check_times`; shared id-text helper | none |
| reads | `backend/roombooker/db.py` | `day_bookings(...)`, `free_rooms(...)`: one SQL each, read path | database down → U1 handler 500 |
| routes | `backend/roombooker/api.py` | `GET /api/rooms/available` and `GET /api/rooms/{room_id}/day` (different segment counts, so no route clash; the finder is still declared first as the contract asks) | per request |
| Day view page | `frontend/src/pages/DayPage.jsx` + `components/DaySlots.jsx` | M5, no name needed | page only |
| Find a room page | `frontend/src/pages/FindPage.jsx` + `components/RoomFinder.jsx` | M6, name first, books with `createBooking` | page only |
| API calls | `frontend/src/api.js` | `getDay(roomId, date)`, `findRooms(people, start, end)` | page only |
| Top bar | `frontend/src/components/TopBar.jsx`, `App.jsx` | "Day" and "Find" links and routes | — |

```mermaid
flowchart LR
  DayPage --> api_js[api.js]
  FindPage --> api_js
  api_js --> routes[api.py routes]
  routes --> availability
  routes --> bookings_rules[bookings.py rules]
  routes --> reads[db.py reads]
  FindPage -->|createBooking| booking_route[POST /api/bookings U2]
```

Text alternative: both pages call `api.js`; the routes use the pure availability module, the reused booking rules and two db.py reads. The Find page books through the existing U2 route.

Blast radius: a fault in U4 affects only its two routes and pages; no write path changes, so booking, listing and cancelling are untouched.
