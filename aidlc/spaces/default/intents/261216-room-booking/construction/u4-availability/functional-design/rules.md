# Business Rules — U4 `u4-availability`

Sources: `requirements.md` (FR7.1, FR7.2, FR2.2–FR2.6, FR4.1, FR6.1, FR6.5, NFR2, NFR3), `stories.md` (AC4.1.1–AC4.1.4, AC4.2.1–AC4.2.3, AC2.2.1–AC2.2.4), `contract-summary.md` (C1 routes `/api/rooms/{room_id}/day` and `/api/rooms/available`, `Slot`, shared rules), `components.md` (Availability), `unit-of-work.md` (U4), `mockups.md` (M0, M5, M6), `interaction-spec.md` (DaySlots and RoomFinder, shared rules), answers in `functional-design-questions.md` (Q1 = A separate rows, Q2 = A book straight away, Q3 = A only Find asks for the name).

Rule groups: BR9 day view API, BR10 room finder API, BR11 the two pages. (BR1–BR8 belong to earlier units.)

```yaml
rules:
  # ---- BR9 Day view API: GET /api/rooms/{room_id}/day?date=YYYY-MM-DD ----
  - id: BR9.1
    statement: A room id that is not 1 to 10 ASCII digits with a value from 1 to 2147483647 is an unknown room.
    category: validation
    applies_to: DayWindow.room_id
    trigger: day view request
    logic: IF the path text is not 1-10 ASCII digits OR its value is outside 1..2147483647 THEN answer as for an unknown room
    violation: 404 {"detail": "Room not found."}, never FastAPI's 422
    source: FR7.1, NFR2
  - id: BR9.2
    statement: The date is required and must be a real calendar date written YYYY-MM-DD whose next day exists.
    category: validation
    applies_to: DayWindow.date
    trigger: day view request, after BR9.1
    logic: IF date is missing, not exactly YYYY-MM-DD, not a real date, or the last representable date THEN refuse
    violation: 422 {"detail": "Date must be like 2026-12-21."}
    source: FR7.1, NFR2, NFR3
  - id: BR9.3
    statement: A room id that passes BR9.1 but has no room is refused.
    category: validation
    applies_to: Room
    trigger: day view request, after BR9.2
    logic: IF no room has this id THEN refuse
    violation: 404 {"detail": "Room not found."}
    source: FR7.1 (AC4.1.4)
  - id: BR9.4
    statement: The day runs from the date at 00:00:00 to the next day at 00:00:00; a booking belongs to the day when it starts before the day end and ends after the day start.
    category: calculation
    applies_to: DayWindow, Booking
    trigger: building the slots
    logic: IF booking.start_at < day_end AND booking.end_at > day_start THEN it is in the day
    violation: none (a booking that only touches the day is not in it)
    source: FR7.1
  - id: BR9.5
    statement: Each booking in the day is clipped to the day and becomes its own booked slot.
    category: calculation
    applies_to: Slot
    trigger: building the slots
    logic: slot.start = later of booking.start_at and day_start; slot.end = earlier of booking.end_at and day_end; status booked. Touching bookings stay separate rows (Q1 = A)
    violation: none
    source: FR7.1 (AC4.1.1, AC4.1.3), Q1
  - id: BR9.6
    statement: Free slots fill every gap of positive length between the day start, the booked slots and the day end.
    category: calculation
    applies_to: Slot
    trigger: building the slots
    logic: walk the booked slots in start order; IF the gap before a slot (or before the day end) is longer than zero THEN add a free slot for it
    violation: none
    source: FR7.1 (AC4.1.1)
  - id: BR9.7
    statement: The slots are in time order, never overlap, have no gaps, start at the day start and end at the day end; a day with no booking is one free slot from 00:00 to the next day 00:00.
    category: constraint
    applies_to: Slot list
    trigger: answering the day view
    logic: the answer is 200 with the list; times are YYYY-MM-DDTHH:MM:SS
    violation: none
    source: FR7.1 (AC4.1.2), NFR3
  - id: BR9.8
    statement: The day view only reads; it needs no X-User, accepts any date (past or future) and never shows who booked.
    category: policy
    applies_to: day view
    trigger: every day view request
    logic: no write, no name check; slots carry only start, end and status
    violation: none
    source: FR4.1, FR7.1, contract C1 Slot

  # ---- BR10 Room finder API: GET /api/rooms/available?people=&start=&end= ----
  - id: BR10.1
    statement: People is required and must be a whole number written in ASCII digits, from 1 to 2147483647.
    category: validation
    applies_to: RoomSearch.people
    trigger: room search request, checked first
    logic: IF people is missing, not 1-10 ASCII digits, or outside 1..2147483647 THEN refuse
    violation: 422 {"detail": "People must be a whole number of at least 1."}
    source: FR7.2 (AC4.2.3), NFR2
  - id: BR10.2
    statement: Start and end follow exactly the booking time rules and messages - date-time form, quarter hour, end after start, at most 2 hours, no start in the past by the server clock.
    category: validation
    applies_to: RoomSearch.start, RoomSearch.end
    trigger: room search request, after BR10.1
    logic: apply the U2 time rules in the U2 order with the same clock; any failure refuses
    violation: 422 with the U2 message, e.g. {"detail": "Times must be on the quarter hour (:00, :15, :30 or :45)."}
    source: FR7.2 (AC4.2.3), FR2.2, FR2.3, FR2.4, AC2.2.1-AC2.2.4
  - id: BR10.3
    statement: A room fits when its capacity is at least the number of people.
    category: calculation
    applies_to: Room
    trigger: room search
    logic: IF room.capacity >= people THEN it fits
    violation: none (the room is left out)
    source: FR7.2 (AC4.2.1)
  - id: BR10.4
    statement: A room is free when none of its bookings overlaps the searched time; touching is not overlapping.
    category: calculation
    applies_to: Room, Booking
    trigger: room search
    logic: IF no booking of the room has start_at < search.end AND end_at > search.start THEN it is free
    violation: none (the room is left out)
    source: FR7.2 (AC4.2.1), FR2.5
  - id: BR10.5
    statement: The answer is 200 with every room that fits and is free, as id, name and capacity, ordered like the room list (name ignoring case, then id); none is an empty list.
    category: constraint
    applies_to: Room list
    trigger: answering the room search
    logic: list = rooms where BR10.3 AND BR10.4, in room-list order
    violation: none
    source: FR7.2 (AC4.2.1, AC4.2.2), contract C1
  - id: BR10.6
    statement: The room search only reads and needs no X-User; its answer is a snapshot, so a later booking of a listed room can still be refused with 409.
    category: policy
    applies_to: room search
    trigger: every room search
    logic: no write, no name check; the database guard (U2) still decides any booking made afterwards
    violation: none
    source: FR4.1, FR2.5, NFR1

  # ---- BR11 Pages ----
  - id: BR11.1
    statement: The Day view page (M5) opens without a name, offers a room select from the room list and a date (today by default), and on Show lists the slots as "HH:MM - HH:MM Free" or "Booked", the day end written 24:00.
    category: policy
    applies_to: Day view page
    trigger: opening /day, pressing Show
    logic: no NameGate (Q3 = A); loading text "Loading the day..."; a day that is one free slot shows "Free all day (00:00 - 24:00)"; no rooms shows "No rooms yet." with a link to Rooms; an error shows the API detail, or "API not reachable"
    violation: none
    source: FR7.1, FR6.5, M5, Q3
  - id: BR11.2
    statement: The Find a room page (M6) asks for the name first, then offers People (at least 1) and the Book page's date and time controls, and on Find lists each room as name, "N seats" and a "Book this room" button.
    category: policy
    applies_to: Find a room page
    trigger: opening /find, pressing Find
    logic: NameGate first (Q3 = A); searching text "Finding rooms..."; no result shows "No room is free for N people at that time."; an error shows the API detail, or "API not reachable"; Find is disabled while searching
    violation: none
    source: FR7.2 (AC4.2.2), FR6.1, FR6.5, M6, Q3
  - id: BR11.3
    statement: "Book this room" books that room straight away for the searched times, with the Book page's messages.
    category: policy
    applies_to: Find a room page
    trigger: pressing Book this room
    logic: send the booking with X-User (Q2 = A); while sending the button reads "Booking..." and is disabled; 201 shows "Booked Atlas, 2026-12-21 10:00 to 11:00." with a link to My bookings and removes the row; 409 shows "That room is already booked at that time." and removes the row; any other error shows the API detail and keeps the row
    violation: none
    source: FR7.2, FR2.1, FR2.5, FR6.5, M6, Q2
  - id: BR11.4
    statement: The top bar shows the "Day" and "Find" links once these pages exist, marked aria-current on their own page.
    category: policy
    applies_to: top bar (M0)
    trigger: every page
    logic: add the two links after My bookings
    violation: none
    source: M0, unit-of-work-story-map.md (links added as each page lands)
```

## Rules summary

| ID | Rule | Refusal |
|---|---|---|
| BR9.1 | Room id text must be 1–10 ASCII digits, 1…2147483647 | 404 "Room not found." |
| BR9.2 | Date must be a real YYYY-MM-DD with a next day | 422 "Date must be like 2026-12-21." |
| BR9.3 | Room must exist | 404 "Room not found." |
| BR9.4 | A booking is in the day when it starts before the day end and ends after the day start | — |
| BR9.5 | Each booking in the day is clipped and is its own booked slot | — |
| BR9.6 | Free slots fill every gap longer than zero | — |
| BR9.7 | Slots ordered, no gaps or overlaps, cover 00:00 to next 00:00 | — |
| BR9.8 | Read-only, no X-User, any date, no names | — |
| BR10.1 | People 1…2147483647, ASCII digits | 422 "People must be a whole number of at least 1." |
| BR10.2 | Start and end follow the booking time rules | 422 with the booking message |
| BR10.3 | Capacity at least people | — |
| BR10.4 | No overlapping booking (touching is fine) | — |
| BR10.5 | 200 with matching rooms in room-list order, or [] | — |
| BR10.6 | Read-only snapshot; a later booking can still get 409 | — |
| BR11.1 | Day view page, no name needed | — |
| BR11.2 | Find a room page, name first | — |
| BR11.3 | "Book this room" books straight away | — |
| BR11.4 | Top bar gains Day and Find | — |
