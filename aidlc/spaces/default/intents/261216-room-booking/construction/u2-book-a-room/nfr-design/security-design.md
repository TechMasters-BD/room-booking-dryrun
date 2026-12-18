# Security Design — U2 `u2-book-a-room`

Sources: U2 `security-requirements.md` (NFR2.3, S2.1–S2.7), `rules.md` (BR4.1–BR4.4, BR5.1, BR5.2), `contract-summary.md` (C1 shared rules), the built U1 `backend/roombooker/api.py` (error handlers) and `rooms.py` (pure input rules).

## Caller name (S2.1, S2.2)

- `bookings.caller_name(header_value)` (pure, new module `backend/roombooker/bookings.py`): trims; missing or blank raises `CallerNameError("Your name is required.")`; over 100 characters raises `CallerNameError("Your name must be at most 100 characters.")`. Length is counted in Unicode characters, as for room names.
- `api.py` reads `X-User` with FastAPI's `Header(default=None)` and calls it first; `CallerNameError` → 400 `{"detail": ...}`.

## Body and time rules (S2.3, BR4.3, BR4.5–BR4.8)

- `bookings.clean_booking(body, now)` (pure) returns `(room_id, start, end)` or raises `BookingInputError(message)` → 422, checks in this order: JSON object; `room_id` is an `int` and not a `bool` ("Room must be chosen."); `start` and `end` are strings that parse as real date-times ("Start and end must be date-times like 2026-12-21T10:15:00."); quarter hour; end after start; at most 2 hours; not before `now`.
- The route reads the raw JSON body as U1's room route does, so no FastAPI model can leak its own 422 format.

## Errors (NFR2.3, S2.5)

| Cause | Answer |
|---|---|
| `CallerNameError` | 400 with its message |
| `BookingInputError` | 422 with its message |
| `db.RoomNotFound` | 404 "Room not found." |
| `db.BookingOverlap` | 409 "That room is already booked at that time." |
| anything else | U1's 500 "Something went wrong." |

No database message, constraint name or other owner reaches a response.

## SQL (S2.4)

All booking statements are constants with `?` placeholders run through U1's `sql()`; values are always parameters.

## Page (S2.6, S2.7, BR5.1, BR5.2)

- The name is read from and written to `sessionStorage` under the key `roombooker.name` only, by one small module `frontend/src/name.js`.
- `api.js` adds `X-User` to every request when a name is stored; the NameGate makes sure one is stored before any page that books.
- Errors show the API `detail`, or "API not reachable" when the call fails or the body has no `detail`; never a status code.
