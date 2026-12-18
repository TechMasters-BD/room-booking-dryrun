# Domain Design — Questions

Inputs: `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, team layout rules (all routes in `backend/roombooker/api.py`, only `backend/roombooker/db.py` touches the database). Components here are logical building blocks; the file layout above is kept either way.

## Q1. [Architect] How to split the backend into building blocks
Entities: Room (name, capacity) and Booking (room, user, start, end).

A. Four blocks: Rooms (owns Room), Bookings (owns Booking and every booking rule), Availability (stretch: day view and room finder, reads rooms and bookings, owns no data), Health. Plus the Web App on the front end.
B. Two blocks: one Booking API (rooms, bookings, availability, health together) and the Web App.
X. Other (please specify)

[Answer]: A

## Q2. [Architect] Where the booking rules (quarter hour, 2 hours, no past start, no overlap) live
The no-overlap rule must be enforced by the database itself (project rule).

A. A small pure-Python rules module inside Bookings checks times (testable with no database); the database constraint is the final word on overlap and its refusal is turned into the 409
B. All checks in the route handlers in `api.py`, plus the database constraint
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Backend split into four building blocks: Rooms (owns Room), Bookings (owns Booking and every booking rule), Availability (stretch, read-only, owns no data), Health; plus the Web App on the front end
- The file layout stays: all routes in `api.py`, only `db.py` talks to the database
- Booking time rules sit in a small pure-Python rules module inside Bookings, testable without a database; the database constraint has the final word on overlap and its refusal becomes the 409

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
