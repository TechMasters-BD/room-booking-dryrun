# Functional Design Questions — U2 `u2-book-a-room`

Unit: Book a room (US2.1, US2.2, US2.3; M1 "Who are you?", M3 Book page). Contracts C1 (`POST /api/bookings`) and C2 (U2 owns the no-overlap guard).

## Question 1
How should the database itself refuse overlapping bookings of the same room (NFR1, AC2.3.4, AC2.3.5)?

A) PostgreSQL: an exclusion constraint on room and time range (needs the `btree_gist` extension, created by the schema step). SQLite: a trigger that refuses an insert or update overlapping a row of the same room; SQLite allows only one writer at a time, so the trigger cannot race. Both added as schema step 2. (Recommended)
B) A trigger on both engines; on PostgreSQL the trigger first locks the room's row so two requests cannot pass the check together
C) A separate "slots" table with one row per room and quarter hour and a unique index on it (simple constraint, many rows)
X) Other (please specify)

[Answer]: A

## Question 2
What does "a booking cannot start in the past" compare against (FR2.4, AC2.2.4)?

A) The server's local clock at the moment of the request: a start before now is refused (at 14:05, 14:00 is refused and 14:15 is accepted) (Recommended)
B) The current quarter hour is still allowed (at 14:05, 14:00 is accepted)
X) Other (please specify)

[Answer]: A

## Question 3
What limits apply to the name in the `X-User` header (FR4.1, FR6.1)?

A) Trimmed; blank is 400; at most 100 characters, longer is 400 "Your name must be at most 100 characters."; the NameGate form enforces the same limit (Recommended)
B) Trimmed; blank is 400; no length limit
X) Other (please specify)

[Answer]: A
