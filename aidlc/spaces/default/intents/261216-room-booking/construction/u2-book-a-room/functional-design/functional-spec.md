# Functional Specification — U2 `u2-book-a-room`

Implements US2.1, US2.2 and US2.3 from `stories.md`. Sources: `unit-of-work.md` (U2), `contract-summary.md` (C1, C2), `requirements.md`, `mockups.md` (M0 name area, M1, M3), `interaction-spec.md` (NameGate, BookingForm), `entities.md` and `rules.md` in this folder.

## Workflows

### W1 Enter a name (M1, BR5.1, BR5.2)
1. The page loads; no name is in the browser session.
2. The top bar shows with an empty name area; the NameGate replaces the page content, its field focused.
3. Sam types a name and presses Continue.
4. Blank or spaces only: "Please enter your name." under the field; stop. Over 100 characters: "Your name must be at most 100 characters."; stop.
5. The trimmed name is stored in the session; the top bar shows it and a Change link; the page Sam asked for appears.
6. Change opens the NameGate again, prefilled; saving replaces the name.

### W2 Book a room (M3, BR4.1–BR4.12, BR5.3)
1. Sam opens Book; the page loads the rooms ("Loading rooms..."). No rooms: "There are no rooms yet." with a link to Rooms; stop.
2. The form shows: Room (name and capacity), Start date and time (today, next quarter hour), End date and time (same date, one hour later).
3. Sam picks the values and presses Book; the button reads "Booking..." and is disabled; the previous message clears.
4. The page sends `POST /api/bookings` with `X-User` and `{room_id, start, end}`, times as `YYYY-MM-DDTHH:MM:00`.
5. The API checks, in order: name (400) → body (422) → room (404) → quarter hour, end after start, at most 2 hours, not in the past (422) → stores the row; the database refuses an overlap (409).
6. 201: "Booked Atlas, 2026-12-21 10:00 to 11:00." with a link to My bookings; the form stays for another booking.
7. Not 2xx: the `detail` is shown in the alert region; no answer: "API not reachable". The button is enabled again.

### W3 Two requests at the same moment (BR4.11, NFR1)
1. Two requests for overlapping slots of the same room pass every check in Python.
2. Both try to insert. PostgreSQL: the exclusion constraint lets exactly one commit; the other fails with an exclusion violation. SQLite: writes are serialised; the second insert's trigger sees the first row and aborts.
3. The API turns that database refusal into 409 "That room is already booked at that time."; exactly one booking is stored.

### W4 Schema step 2 (C2, BR4.11)
1. On start, the schema steps run as in U1. A database at version 1 runs step 2 once, in one transaction, under the same lock.
2. PostgreSQL: create the `btree_gist` extension if missing, then add the exclusion constraint on `bookings`. SQLite: create the before-insert and before-update triggers.
3. Version becomes 2. A database that already holds overlapping rows cannot take the constraint: start stops with a clear log line (cannot happen before U2, since nothing wrote bookings).

## State machines

### Caller name (page)
`no-name` → (Continue, valid) → `named` → (Change) → `changing` → (Continue, valid) → `named`. Invalid input stays in the same state with a field message.

### Book form
`loading` → `empty` (no rooms) | `ready`; `ready` → (Book) → `submitting` → `success` | `error` → (any edit or Book) → `ready`/`submitting`.

### Booking (row)
Created by `POST /api/bookings`. U2 has no other transition; U3 adds deletion.

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
    ROOM ||--o{ BOOKING : "is booked by"
    ROOM {
        integer id
        text name
        integer capacity
    }
    BOOKING {
        integer id
        integer room_id
        text user_name
        datetime start_at
        datetime end_at
    }
```

Text alternative: one Room has zero or more Bookings; each Booking belongs to exactly one Room. Bookings of the same room never overlap.

## Rules summary (derived from `rules.md`)

API: BR4.1 name required (400); BR4.2 name ≤100 (400); BR4.3 body shape (422); BR4.4 room exists (404); BR4.5 quarter hour, BR4.6 end after start, BR4.7 ≤2 hours, BR4.8 not in the past (422); BR4.9 any time, across midnight; BR4.10 and BR4.11 no overlap, enforced by the database (409); BR4.12 201 with the booking. Page: BR5.1 NameGate; BR5.2 X-User on every call; BR5.3 Book page behaviour.

## Frontend components

| Component | Purpose | State / props | Calls |
|---|---|---|---|
| `NameGate` | M1 name form | `initialName`, `onSave(name)`; field message | none |
| `TopBar` (changed) | shows the name and a Change link | `name`, `onChange` | none |
| `App` (changed) | holds the name (sessionStorage), shows NameGate or the page, adds the Book link | name, current page | none |
| `api.js` (changed) | sends `X-User` on every call; `createBooking(body)` | stored name | `POST /api/bookings` |
| `BookingForm` | M3 form | `rooms`, `initialRoomId`, `onBooked` | `createBooking` |
| `BookPage` | loads rooms, shows loading, empty, form and messages | rooms, message | `GET /api/rooms` |

## Test plan (tests first)

- Time rules (pure): quarter hour (10:10 refused, 10:15 accepted), end after start (equal and before refused), ≤2 hours (12:00 accepted, 12:15 refused), past (fixed clock 14:05: 14:00 refused, 14:15 accepted), across midnight accepted, Sunday 06:00 accepted.
- Database: schema step 2 on SQLite; a direct overlapping insert is refused; a touching insert and another room's insert are accepted; an overlapping update is refused; two threads inserting overlapping rows leave exactly one.
- API: 201 shape; 400 missing, blank and too-long name; 422 bad body; 404 unknown room; 422 for each time rule; 409 overlap with the exact message; touching accepted.
- Page: NameGate blank and valid; X-User sent; Book success message; 409 detail shown; empty rooms message.
- PostgreSQL (exclusion constraint, concurrency) runs where a PostgreSQL is available (U5's deploy); the SQLite tests run in `make verify`.
