# Functional Specification — U4 `u4-availability`

Sources: `unit-of-work.md` (U4), `unit-of-work-story-map.md` (US4.1, US4.2 → U4; M5, M6 → U4), `stories.md` (US4.1, US4.2 and their criteria AC4.1.1–AC4.1.4, AC4.2.1–AC4.2.3), `requirements.md` (FR7.1, FR7.2, FR2.2–FR2.5, FR4.1, FR6.1, FR6.5, NFR2, NFR3), `components.md` (Availability, depends on Rooms and Bookings), `contract-summary.md` (C1, C2), `mockups.md` (M0, M5, M6), `interaction-spec.md`, answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A). This file is the source of truth for the workflows below; `entities.md` and `rules.md` are the source of truth for data and rules.

Stories implemented, from `stories.md`: **US4.1** See when a room is free on a day, **US4.2** Find a room that fits my group. Both are Should Have (stretch).

## Scope

- Two read-only API routes, owned by U4: `GET /api/rooms/{room_id}/day?date=` and `GET /api/rooms/available?people=&start=&end=`. The finder route is declared before the day route (contract C1).
- Two pages: Day view (`/day`, M5) and Find a room (`/find`, M6), plus their top bar links.
- No schema change, no write except the booking that "Book this room" sends to the existing U2 route.

## Workflow W1 — Day view API (US4.1)

1. Read the room id from the path as text. If it fails BR9.1, answer 404 "Room not found.".
2. Read `date`. If it fails BR9.2, answer 422 "Date must be like 2026-12-21.".
3. Work out the day: start = date 00:00:00, end = next day 00:00:00 (BR9.4).
4. In one read, check the room exists (BR9.3, else 404 "Room not found.") and fetch its bookings that start before the day end and end after the day start, in start order.
5. Clip each booking to the day; each is one `booked` slot (BR9.5; touching bookings stay separate, Q1 = A).
6. Walk from the day start: before each booked slot, if the gap is longer than zero, add a `free` slot; after the last, add a `free` slot up to the day end if longer than zero (BR9.6).
7. Answer 200 with the slots (BR9.7). No X-User is needed and no name is sent (BR9.8).

Worked examples:

| Bookings of Atlas | Date | Slots |
|---|---|---|
| 10:00–11:00 on 2026-12-21 | 2026-12-21 | free 00:00–10:00, booked 10:00–11:00, free 11:00–24:00 (AC4.1.1) |
| none | 2026-12-21 | free 00:00–24:00 (AC4.1.2) |
| 2026-12-20 23:00 → 2026-12-21 00:30 | 2026-12-21 | booked 00:00–00:30, free 00:30–24:00 (AC4.1.3) |
| 10:00–11:00 and 11:00–12:00 | 2026-12-21 | free, booked 10–11, booked 11–12, free (Q1 = A) |
| 2026-12-21 23:00 → 2026-12-22 00:30 | 2026-12-22 | booked 00:00–00:30, free 00:30–24:00 |
| 2026-12-20 22:00–24:00 (ends at 00:00 on the 21st) | 2026-12-21 | free 00:00–24:00 (touching only, BR9.4) |
| room id 999 does not exist | any valid date | 404 (AC4.1.4) |

"24:00" here means the next day at `00:00:00` in the API (NFR3, contract `Slot`).

## Workflow W2 — Room finder API (US4.2)

1. Read `people`. If it fails BR10.1, answer 422 "People must be a whole number of at least 1.".
2. Read `start` and `end` and apply the booking time rules in the U2 order with the server clock (BR10.2); a failure answers 422 with the U2 message.
3. In one read, select the rooms with capacity at least `people` (BR10.3) and no booking where `start_at < end` and `end_at > start` (BR10.4), in room-list order (BR10.5).
4. Answer 200 with `[{id, name, capacity}, ...]`, or `[]`. No X-User is needed (BR10.6).

Worked example (AC4.2.1): Atlas (10, free), Cove (6, free), Boreal (12, booked 10:00–11:00); 8 people at 10:00–11:00 → `[Atlas]`. A booking of Boreal 09:00–10:00 or 11:00–12:00 only touches, so Boreal would be listed (BR10.4).

## Workflow W3 — Day view page (M5)

1. Opening `/day` needs no name (Q3 = A). The page loads the room list; while it loads, the room select is disabled.
2. No rooms → "No rooms yet." with a link to Rooms; Show stays disabled.
3. Sam picks a room and a date (default today, local) and presses Show; the button reads "Loading..." and is disabled; the list area shows "Loading the day...".
4. 200 → one row per slot: "HH:MM - HH:MM" and the word "Free" or "Booked"; the day end is written "24:00". A single free slot shows "Free all day (00:00 - 24:00)".
5. Error → the API `detail` (or "API not reachable") in the page's alert region; the previous list is cleared.

## Workflow W4 — Find a room page (M6)

1. Opening `/find` with no stored name shows "Who are you?" first (Q3 = A, BR11.2).
2. Sam enters People (number, min 1) and the start and end date and time with the Book page's controls; Find sends the search; the button reads "Finding..." and is disabled; the list area shows "Finding rooms...".
3. 200 with rooms → one row each: name, "N seats", "Book this room". 200 with `[]` → "No room is free for N people at that time." (AC4.2.2).
4. 422 or any error → the API `detail` (or "API not reachable") in the alert region.
5. "Book this room" (Q2 = A) → sends the booking with `X-User` for that room and the searched times; the button reads "Booking..." and all row buttons are disabled while it is in flight.
   - 201 → "Booked Atlas, 2026-12-21 10:00 to 11:00." with a link to My bookings, and the row is removed.
   - 409 → "That room is already booked at that time." and the row is removed (someone got there first, BR10.6).
   - other error (for example 422 because the start passed while Sam waited) → the API `detail`; the row stays.
6. Changing any search field clears the results and messages.

## Page and request states

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Loading: Show or Find pressed
  Loading --> Shown: 200 with items
  Loading --> Empty: 200 with no rooms (Find only)
  Loading --> Error: 4xx or network failure
  Shown --> Booking: Book this room (Find only)
  Booking --> Shown: 201 or 409, row removed
  Booking --> Shown: other error, row kept
  Shown --> Idle: a field changes
  Empty --> Idle: a field changes
  Error --> Loading: Show or Find pressed again
```

Text alternative: each page starts idle; pressing Show or Find loads; the answer shows a list, an empty message (Find) or an error. On Find, booking a listed room removes its row on success or on 409 and keeps it on any other error. Changing a field returns to idle.

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
  ROOM ||--o{ BOOKING : "is booked by"
  DAYWINDOW }o--|| ROOM : "looks at"
  DAYWINDOW ||--|{ SLOT : "is split into"
  ROOMSEARCH }o--o{ ROOM : "matches"
```

Text alternative: a Room has zero or more Bookings. A DayWindow looks at one Room and is split into one or more Slots. A RoomSearch matches zero or more Rooms. Only Room and Booking are stored.

## Rules summary (derived from `rules.md`)

- Day view: bad room id or unknown room → 404; bad date → 422; bookings clipped to 00:00–24:00, each its own booked slot, free slots fill the gaps; no name needed; any date.
- Room finder: people 1 or more, else 422; times follow every booking rule, else 422 with the same message; rooms with enough seats and no overlapping booking, in room-list order; no name needed; a later booking can still get 409.
- Pages: Day view opens without a name; Find a room asks for the name first; "Book this room" books straight away with the Book page's messages; top bar gains Day and Find.

## Notes for later stages

- **Contract change:** the day route reads `room_id` as text so a non-numeric or out-of-range id answers 404 rather than FastAPI's 422, matching U3's booking id rule. `contract-summary.md` lists `room_id` as an integer; the route spec there should note this.
- The day view reads one room's bookings for at most one day plus one booking either side, so its cost does not grow with the whole table beyond the scan U3's choice (no index) already accepts.
- Reuse: the finder must call the same time-rule function as `POST /api/bookings` so messages and order never drift (BR10.2).
- Review notes carried forward (review 1, all Minor):
  - "Book this room" follows M6 and the person's answer Q2 = A (book straight away). That replaces the interaction spec's "hands the chosen room and times to BookingForm".
  - `date`, `people`, `start` and `end` are also read as raw text, so FastAPI's own 422 messages never appear. A missing `start` or `end` gets the U2 date-time message "Start and end must be date-times like 2026-12-21T10:15:00.".
  - Code Generation names the reuse points: a public date-time parse beside `check_times` in `bookings.py`, and a shared "Booked …" message helper in the frontend.
  - The new reads compare times with `_time_value`. The PostgreSQL check script gets a day-view and finder check.
  - If the room list fails to load on the Day view, the page shows the API `detail` or "API not reachable", and Show stays disabled.
