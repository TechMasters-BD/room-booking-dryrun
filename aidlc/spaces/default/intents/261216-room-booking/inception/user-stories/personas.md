# Personas — Room Booker

One persona (Q1, answer A). The vision names a single user group, "staff in one office who book rooms for meetings of 2 to 20 people". There is no sign-in and no admin role, so the same person both sets up rooms and books them.

## Sam, the office staff member

- **Role**: a member of staff in one office. Sam books meeting rooms for meetings of 2 to 20 people and, when a room is missing from the list, adds it. Sam identifies themselves by typing their name, which the page sends as `X-User`.
- **Goals**:
  - Book a room for a meeting quickly and know for certain the room is theirs.
  - See their own bookings and cancel one when plans change.
  - Find a free room that fits the group (stretch).
- **Pain points**:
  - Double bookings: turning up to find someone else in the room.
  - Unclear error messages when a booking fails.
  - Not knowing when a room is free without trying slot after slot.
- **Context**: uses a desktop browser in the office; books a few times a week; a meeting may run late in the evening, so a booking can cross midnight.
- **Tech comfort**: medium.
- **Frequency**: several times a week.

## Priority

Sam is the only persona and the primary one. Every story in `stories.md` is written for Sam.
