# Security Requirements — U4 `u4-availability`

Sources: `functional-spec.md` and `rules.md` (U4 Functional Design: BR9.1, BR9.2, BR9.8, BR10.1, BR10.2, BR10.6, BR11.2, BR11.3, review notes), `requirements.md` (FR4.1, NFR2, accepted limitation: trusted `X-User`, no sign-in), `contract-summary.md` (C1 shared rules, `Slot`), project rules (plain SQL, only `db.py` talks to the database, errors as JSON).

## Threats considered

| Threat | Where | Answer |
|---|---|---|
| SQL injection through `date`, `people`, `start`, `end` or the room id | both routes | S4.1, S4.3 |
| Leaking who booked a room | day view, finder | S4.2 |
| Odd input crashing the API or showing FastAPI's own messages | both routes | S4.3, NFR2.6 |
| Booking from the finder skipping the booking rules or the name | Find a room page | S4.4 |
| Room names shown as HTML | both pages | S4.5 |

## Requirements

| ID | Requirement | Pass / fail |
|---|---|---|
| S4.1 | Every U4 query passes values as parameters; no value is placed in SQL text | Code review; a test with `date=2026-12-21' OR '1'='1` answers 422 and the tables are unchanged |
| S4.2 | Day view slots carry only `start`, `end`, `status`; finder rooms carry only `id`, `name`, `capacity`. No `user_name` leaves the API through U4 | Tests assert the exact keys of each item |
| S4.3 | `room_id`, `date`, `people`, `start`, `end` are read as raw text and checked by U4's own rules: ASCII digits only for numbers (no `+`, spaces, `_` or non-ASCII digits), bounds 1…2147483647, a real calendar date | Tests for `٥`, `+5`, `5_0`, `" 5"`, `99999999999`, `9999-12-31`, `2026-02-30` |
| S4.4 | "Book this room" goes through `POST /api/bookings` with `X-User`, so the U2 name rule, time rules and database overlap guard all apply; the page shows the name form before the search | Frontend test: the request carries `X-User`; with no name, the name form shows |
| S4.5 | Room names and messages are shown as text, never as HTML | React text rendering only; no `dangerouslySetInnerHTML` (code review) |
| S4.6 | The two read routes need no `X-User` (FR4.1: room routes do not); this exposes only free and booked times, which the team accepts with the trusted-name limitation | Test: both routes answer 200 without `X-User` |
