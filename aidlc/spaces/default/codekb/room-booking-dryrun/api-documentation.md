# API Documentation: Room Booker

All routes live in `backend/roombooker/api.py` under `/api`. They are served on the same origin as the page, so there is no CORS. There is no authentication. The caller's identity is the trimmed `X-User` header, 1 to 100 characters.

**Error envelope (always):** `{"detail": "<plain English message>"}`. Unknown paths and wrong methods also get this envelope. An unhandled error is a 500 with `"Something went wrong."`, and the cause goes only to the log. When the API is down in the deploy, nginx answers 503 `{"detail": "API not reachable."}`.

**Times:** `YYYY-MM-DDTHH:MM:SS` local office time with no zone. Requests may also omit the seconds.

## Endpoints

| Method and path | Request | Success | Errors (in check order) |
|---|---|---|---|
| `GET /api/health` | none | 200 `{"status": "ok"}` (never touches the DB) | none |
| `GET /api/rooms` | none | 200 `[{id, name, capacity}]` sorted by name ignoring case | 500 |
| `POST /api/rooms` | JSON `{name, capacity}` | 201 `{id, name, capacity}` | 422 "Request body must be a JSON object." / "Room name is required." / "Room name must be at most 100 characters." / "Capacity must be a whole number from 1 to 1000."; 409 "A room with that name already exists." |
| `GET /api/rooms/available?people&start&end` | query text | 200 `[{id, name, capacity}]`: rooms with capacity >= people and no overlapping booking (touching counts as free) | 422 "People must be a whole number of at least 1.", then the booking time rules |
| `GET /api/rooms/{room_id}/day?date=YYYY-MM-DD` | path + query | 200 `[{start, end, status: "free" or "booked"}]` covering the whole day, never a name | 404 "Room not found." (bad id text); 422 "Date must be like 2026-12-21."; 404 "Room not found." (unknown room) |
| `POST /api/bookings` | header `X-User`; JSON `{room_id, start, end}` | 201 `{id, room_id, room_name, user, start, end}` | 400 "Your name is required." / "Your name must be at most 100 characters."; 422 body ("Request body must be a JSON object.", "Room must be chosen.", "Start and end must be date-times like 2026-12-21T10:15:00."); 404 "Room not found."; 422 times ("Times must be on the quarter hour (:00, :15, :30 or :45).", "The end must be after the start.", "A booking can last at most 2 hours.", "A booking cannot start in the past."); 409 **"That room is already booked at that time."** |
| `GET /api/bookings/mine` | header `X-User` | 200 the caller's bookings that have not ended, earliest first (Booking shape) | 400 name |
| `DELETE /api/bookings/{booking_id}` | header `X-User` | 204, no body | 400 name; 404 "Booking not found." (bad id or none); 403 "You can only cancel your own bookings."; 409 "This booking has already started." |

`/api/rooms/available` is declared before `/api/rooms/{room_id}/day`, and `/api/bookings/mine` before `/api/bookings/{booking_id}`, so the fixed segments are never read as ids. Ids must be 1 to 10 ASCII digits with a value of 1 to 2147483647.

**Logging:** each request writes one line to stdout: method, path, status and milliseconds. Bodies, query strings, headers and names are never logged.

## Internal Interfaces

### Frontend client (`frontend/src/api.js`)
- `getJson(path)`, `postJson(path, data)`, `deleteJson(path)` resolve to the JSON body (or `undefined` for a 204).
  - On a non-2xx answer they throw `Error(detail)` with `.status`.
  - On a network failure, or an error with no `detail`, they throw `Error("API not reachable")` (`NOT_REACHABLE`).
- Helpers: `createBooking(body)`, `listMyBookings()`, `cancelBooking(id)`, `getDay(roomId, date)`, `findRooms(people, start, end)`. `RoomsPage`, `BookPage`, `DayPage` and `ApiBadge` call `getJson` directly. `RoomForm` calls `postJson`.
- `X-User` is added to every call when `name.js` has a stored name.

### Name store (`frontend/src/name.js`)
`loadName()` and `saveName(name)` work on `sessionStorage["roombooker.name"]`. The name is trimmed and limited to `NAME_MAX_LENGTH = 100`, and nothing is written to `localStorage`.

### Backend module boundaries
- `rooms.clean_room(body)` returns `(name, name_key, capacity)`.
- `bookings.caller_name`, `clean_booking(body, now)`, `parse_date_time`, `check_times` and `booking_id` are the booking rules.
- `availability.whole_number`, `day_window` and `day_slots` are the availability rules.
- `db.migrate`, `create_room`, `list_rooms`, `room_exists`, `create_booking`, `list_bookings_for`, `cancel_booking`, `day_bookings` and `free_rooms` are the database calls.

## Contract Notes for the Restyle Intent

- **Keep every API as it is.** No endpoint, shape or message changes are expected from a restyle.
- **The 409 text.** `docs/ui/README.md` lists a 409 message "<Room> is already booked <from> to <to>". The API sends "That room is already booked at that time.", and frontend tests assert that text. The two cannot both hold unless something changes. This needs a decision in Requirements Analysis.
- **Capacity.** The mockup copy "Rooms hold 2 to 20 people" / placeholder "2 to 20" differs from the API range of 1 to 1000. Any copy change is display-only, and the API rule stays.
