# Business Rules — U2 `u2-book-a-room`

Sources: `requirements.md` (FR2.1–FR2.6, FR4.1, FR6.1, FR6.3, FR6.5, NFR1–NFR3), `stories.md` (US2.1–US2.3), `contract-summary.md` (C1 shared rules, `POST /api/bookings`, C2 guard owner), `mockups.md` (M1, M3) and `interaction-spec.md` (NameGate, BookingForm, shared rules), answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

Check order on `POST /api/bookings`: caller name (400) → body shape (422) → room exists (404) → time rules (422, in the order BR4.5, BR4.6, BR4.7, BR4.8) → overlap (409). The first failing check answers.

```yaml
rules:
  - id: BR4.1
    statement: Booking calls need the caller's name in X-User
    category: authorization
    applies_to: POST /api/bookings (and every later booking route)
    trigger: request received
    logic: IF X-User is missing or blank after trimming THEN refuse
    violation: '400 {"detail": "Your name is required."}'
    source: FR4.1
  - id: BR4.2
    statement: The caller's name is at most 100 characters
    category: validation
    applies_to: X-User
    trigger: request received
    logic: IF the trimmed X-User is longer than 100 characters THEN refuse
    violation: '400 {"detail": "Your name must be at most 100 characters."}'
    source: FR4.1
  - id: BR4.3
    statement: The body is a JSON object with an integer room_id and start and end date-times
    category: validation
    applies_to: BookingRequest
    trigger: request received
    logic: IF the body is not a JSON object THEN "Request body must be a JSON object."; IF room_id is missing or not a whole number THEN "Room must be chosen."; IF start or end is missing or not YYYY-MM-DDTHH:MM[:SS] THEN "Start and end must be date-times like 2026-12-21T10:15:00."
    violation: 422 with that detail
    source: FR2.1, NFR2, NFR3
  - id: BR4.4
    statement: The room must exist
    category: constraint
    applies_to: BookingRequest.room_id
    trigger: after BR4.3
    logic: IF no room has this id THEN refuse
    violation: '404 {"detail": "Room not found."}'
    source: FR2.1
  - id: BR4.5
    statement: Start and end are on the quarter hour
    category: validation
    applies_to: start, end
    trigger: after BR4.4
    logic: IF the minutes of start or end are not 00, 15, 30 or 45, or the seconds are not 00, THEN refuse
    violation: '422 {"detail": "Times must be on the quarter hour (:00, :15, :30 or :45)."}'
    source: FR2.2
  - id: BR4.6
    statement: The end is after the start
    category: validation
    applies_to: start, end
    trigger: after BR4.5
    logic: IF end <= start THEN refuse
    violation: '422 {"detail": "The end must be after the start."}'
    source: FR2.3
  - id: BR4.7
    statement: A booking lasts at most 2 hours
    category: validation
    applies_to: start, end
    trigger: after BR4.6
    logic: IF end - start > 2 hours THEN refuse
    violation: '422 {"detail": "A booking can last at most 2 hours."}'
    source: FR2.3
  - id: BR4.8
    statement: A booking cannot start in the past
    category: policy
    applies_to: start
    trigger: after BR4.7
    logic: IF start < the server's local clock at the moment of the request THEN refuse (at 14:05, 14:00 is refused, 14:15 is accepted)
    violation: '422 {"detail": "A booking cannot start in the past."}'
    source: FR2.4
  - id: BR4.9
    statement: Any day and any time of day is allowed, including across midnight
    category: policy
    applies_to: start, end
    trigger: time rules
    logic: no business-hours or same-day check; 23:00 to 00:30 the next day passes BR4.5–BR4.7
    violation: none
    source: FR2.6, FR2.3
  - id: BR4.10
    statement: A room is never double-booked
    category: constraint
    applies_to: Booking
    trigger: insert
    logic: IF another booking of the same room has other.start < end AND start < other.end THEN refuse; touching (other.end = start) and other rooms are allowed
    violation: '409 {"detail": "That room is already booked at that time."}'
    source: FR2.5, FR6.5
  - id: BR4.11
    statement: The database itself enforces BR4.10 on both engines, so concurrent requests leave exactly one booking
    category: constraint
    applies_to: bookings table
    trigger: any insert or update, from the API or directly
    logic: schema step 2 adds the guard (PostgreSQL exclusion constraint with btree_gist on [start_at, end_at); SQLite before-insert and before-update triggers); the API maps the database refusal to the BR4.10 409; there is no separate Python pre-check that could disagree
    violation: database refuses the row; API answers 409
    source: NFR1
  - id: BR4.12
    statement: A stored booking is answered with 201 and the full booking
    category: calculation
    applies_to: POST /api/bookings
    trigger: insert succeeded
    logic: answer 201 with id, room_id, room_name, user (trimmed X-User), start and end as YYYY-MM-DDTHH:MM:SS
    violation: none
    source: FR2.1
  - id: BR5.1
    statement: The page asks for a name before anything else and keeps it for the browser session
    category: validation
    applies_to: NameGate
    trigger: no name in sessionStorage, or Change pressed
    logic: IF the trimmed name is blank THEN "Please enter your name."; IF longer than 100 characters THEN "Your name must be at most 100 characters."; ELSE store it trimmed, show it in the top bar with a Change link, and show the page asked for
    violation: message under the field; focus stays in the field
    source: FR6.1
  - id: BR5.2
    statement: Every API call from the page sends X-User with the stored name
    category: authorization
    applies_to: page API client
    trigger: any API call
    logic: add header X-User = stored name; without a name, NameGate is shown and no booking call is made
    violation: none
    source: FR6.1, FR4.1
  - id: BR5.3
    statement: The Book page only offers valid choices and shows the API's answer
    category: validation
    applies_to: BookingForm
    trigger: page load, input, submit
    logic: rooms from GET /api/rooms (name and capacity); time selects offer only quarter hours; start defaults to today at the next quarter hour, end to one hour later; the end date follows the start date until edited; while sending, the button reads "Booking..." and is disabled; on 201 show "Booked <room>, <start> to <end>." (times as YYYY-MM-DD HH:MM) with a link to My bookings and keep the form; on an error show the API detail; on no answer show "API not reachable"; with no rooms show "There are no rooms yet." and a link to Rooms
    violation: message in the page's alert region
    source: FR6.3, FR6.5
```

## Summary

| ID | Rule | Answer when broken |
|---|---|---|
| BR4.1 | X-User required | 400 "Your name is required." |
| BR4.2 | Name ≤ 100 characters | 400 "Your name must be at most 100 characters." |
| BR4.3 | Body shape | 422 (three messages) |
| BR4.4 | Room exists | 404 "Room not found." |
| BR4.5 | Quarter-hour times | 422 |
| BR4.6 | End after start | 422 |
| BR4.7 | At most 2 hours | 422 |
| BR4.8 | Not in the past (server clock) | 422 |
| BR4.9 | Any time, across midnight | — |
| BR4.10 | No overlap, same room | 409 "That room is already booked at that time." |
| BR4.11 | Database enforces BR4.10 on both engines | 409 |
| BR4.12 | 201 with the booking | — |
| BR5.1 | NameGate | field message |
| BR5.2 | X-User on every call | — |
| BR5.3 | Book page behaviour | alert region |
