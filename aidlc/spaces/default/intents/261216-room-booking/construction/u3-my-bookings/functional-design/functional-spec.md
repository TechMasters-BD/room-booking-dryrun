# Functional Spec — U3 `u3-my-bookings`

Sources: `entities.md` and `rules.md` in this folder; `stories.md` (US3.1, US3.2); `requirements.md` (FR3, FR4.1, FR6.4); `components.md` (Bookings component: `db.py` is the only module talking to the database, routes in `api.py`); `contract-summary.md` (operations and Booking schema, C1); `unit-of-work.md` and `unit-of-work-story-map.md` (U3 → US3.1, US3.2); mockups M0 and M4; answers in `functional-design-questions.md` (Q1–Q3 = A).

## API

### `GET /api/bookings/mine`

```text
X-User: Sam
200 [ {"id": 7, "room_id": 1, "room_name": "Atlas", "user": "Sam",
       "start": "2026-12-21T10:00:00", "end": "2026-12-21T11:00:00"}, ... ]
400 {"detail": "Your name is required."}
```

- `bookings.caller_name(x_user)` (U2) → `db.list_bookings_for(user_name, now)`:
  `SELECT b.id, b.room_id, r.name, b.user_name, b.start_at, b.end_at FROM bookings b JOIN rooms r ON r.id = b.room_id WHERE b.user_name = ? AND b.end_at > ? ORDER BY b.start_at, b.id` with bound parameters; times returned as `YYYY-MM-DDTHH:MM:SS` on both databases.

### `DELETE /api/bookings/{booking_id}`

```text
X-User: Sam
204 (no body)
400 {"detail": "Your name is required."}
403 {"detail": "You can only cancel your own bookings."}
404 {"detail": "Booking not found."}
409 {"detail": "This booking has already started."}
```

- The path parameter is read as text and checked by `bookings.booking_id(text)` (BR7.2), so FastAPI's own 422 for a non-number never appears.
- `db.cancel_booking(booking_id, user_name, now)` inside one `write()` transaction: select owner and start → raise `BookingNotFound`, `NotYourBooking` or `BookingStarted`, or delete. The API maps these to 404, 403, 409, else 204.

### `POST /api/bookings` (U2, small fix)

- `read_booking` also refuses a `room_id` outside 1 … 2147483647 with a new `RoomOutOfRange` reason that the API answers as 404 "Room not found." (BR7.8).

## Page — `/my-bookings` (M4)

```text
My bookings
Room     Start              End
Atlas    2026-12-21 10:00   2026-12-21 11:00   [Cancel]
Boreal   2026-12-21 09:00   2026-12-21 10:30   In progress
```

| State | Shown |
|---|---|
| loading | "Loading your bookings..." |
| empty | "You have no bookings yet." + link to Book |
| list | rows earliest first; Cancel on upcoming rows, "In progress" otherwise |
| confirming | "Cancel this booking?" [Yes, cancel] [No] in that row |
| cancelled | row removed; "Booking cancelled." |
| error | API `detail` next to the row; row stays |
| API down | "API not reachable" |

- Components: `pages/MyBookingsPage.jsx`, `components/BookingRow.jsx`; `api.js` gains `listMyBookings()` and `cancelBooking(id)` (both send `X-User`).
- The route `/my-bookings` already exists in the top bar (U2); the name gate is shown first when no name is stored (same as Book).
- Plain JavaScript, styles in `frontend/src/styles.css`, plain English strings (team rule).

## Acceptance mapping

| AC | Covered by |
|---|---|
| AC3.1.1 | BR6.2, BR6.4 |
| AC3.1.2 | BR6.5, BR8.6 |
| AC3.1.3 | BR6.1 |
| AC3.2.1 | BR7.6, BR8.5 |
| AC3.2.2 | BR7.4 |
| AC3.2.3 | BR7.2, BR7.3 |
