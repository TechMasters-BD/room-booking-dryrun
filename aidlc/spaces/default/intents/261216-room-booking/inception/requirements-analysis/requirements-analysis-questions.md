# Requirements Analysis — Questions

The vision (`docs/vision.md`) leaves four questions open for the facilitator, and lists two stretch goals.
These answers decide the booking rules the API and the database enforce.

## Q1. [Product owner] Business hours
The vision asks "What are business hours?" Bookings outside them would be refused (times are local office time).

A. 08:00 to 18:00, Monday to Friday
B. 09:00 to 17:00, Monday to Friday
C. 08:00 to 18:00, every day
D. No limit: any time of day, any day
X. Other (please specify)

[Answer]: D

## Q2. [Product owner] When bookings may start and end
The vision asks whether a booking can start on the half hour or the quarter hour. The same step would apply to the end time.

A. Quarter hours (:00, :15, :30, :45)
B. Half hours (:00, :30)
C. Whole hours only
D. Any minute
X. Other (please specify)

[Answer]: A

## Q3. [Product owner] Longest allowed booking
The vision asks for the longest allowed booking. Longer requests would be refused with a clear message.

A. 4 hours
B. 2 hours
C. 8 hours (a full business day)
D. No limit within business hours
X. Other (please specify)

[Answer]: B

## Q4. [Product owner] Removing a room that has bookings
The vision asks what happens to bookings when a room is removed. ("Create and list rooms" is in scope; removing a room is not mentioned elsewhere.)

A. Removing rooms is out of scope for this iteration (no delete endpoint)
B. A room with future bookings cannot be removed; the API refuses with a clear message
C. Removing a room cancels all its future bookings
X. Other (please specify)

[Answer]: A

## Q5. [Product owner] Stretch goals (select all that apply)
The vision lists two stretch goals "only if time allows". Which should be requirements now (planned as later units, after the core)?

A. See when a room is free on a given day
B. Find a room that fits a group at a given time
C. Neither: leave both out of this iteration
X. Other (please specify)

[Answer]: A, B

## Consolidated Summary Confirmation

- Bookings can be made at any time of day, on any day (no business hours)
- Start and end times fall on quarter hours (:00, :15, :30, :45)
- A booking lasts at most 2 hours
- Removing rooms is out of scope for this iteration
- Both stretch goals are requirements, planned after the core: see when a room is free on a given day, and find a room that fits a group at a given time
- Assumptions I'll write down unless you say otherwise: a booking must end after it starts and cannot start in the past; room capacity is a whole number from 1 upward and room names are unique; you can cancel only your own bookings (matched by the `X-User` name); a booking may cross midnight

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
