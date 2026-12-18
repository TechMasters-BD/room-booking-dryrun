# User Stories — Room Booker

Source: `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md` (FR1–FR7, NFR1–NFR5), team practices in `aidlc/spaces/default/intents/261216-room-booking/inception/practices-discovery/team-practices.md`, and the answers in `user-stories-questions.md`.
Persona: Sam, the office staff member (`personas.md`). Grouped by feature area (Q2). Stretch goals are Should Have (Q3); everything else is Must Have.

All times are local office time as ISO 8601 without a time zone (NFR3). Every API error is JSON `{"detail": "<message>"}` (NFR2) and the page shows that message (FR6.5).

## 1. Rooms

### US1.1 Create a room — Must Have
As Sam, I want to add a room with a name and a capacity, so that colleagues can book it.
Requirements: FR1.1, FR6.2, NFR2

- **AC1.1.1** Given no room named "Atlas" exists, when Sam creates "Atlas" with capacity 8, then the API answers 201 with the room's id, name and capacity, and "Atlas" appears on the Rooms page.
- **AC1.1.2** Given Sam leaves the name empty, when Sam submits the form, then the API answers 422 with a `detail` message and the page shows it, keeping what Sam typed.
- **AC1.1.3** Given Sam enters capacity 0, -1 or 2.5, when Sam submits, then the API answers 422 with a `detail` message.
- **AC1.1.4** Given a room named "Atlas" exists, when Sam creates another "Atlas", then the API answers 409 with a `detail` message saying the name is taken.

### US1.2 See the list of rooms — Must Have
As Sam, I want to see all rooms with their capacity, so that I can pick one that fits my meeting.
Requirements: FR1.2, FR6.2, NFR5

- **AC1.2.1** Given rooms "Atlas" (8) and "Boreal" (12) exist, when Sam opens the Rooms page, then both are listed with their capacities.
- **AC1.2.2** Given no rooms exist, when Sam opens the Rooms page, then the page says there are no rooms yet and offers the create form.
- **AC1.2.3** Given rooms were created, when the API restarts, then `GET /api/rooms` still returns them.

## 2. Booking

### US2.1 Book a room — Must Have
As Sam, I want to book a room for a start and end time, so that the room is reserved for my meeting.
Requirements: FR2.1, FR2.6, FR4.1, FR6.1, FR6.3

- **AC2.1.1** Given Sam has entered their name and room "Atlas" is free tomorrow 10:00–11:00, when Sam books it, then the API answers 201 with the booking (id, room, user "Sam", start, end) and the page shows it.
- **AC2.1.2** Given Sam has not entered a name, when the page calls the booking API without an `X-User` header (or with a blank one), then the API answers 400 with a `detail` message.
- **AC2.1.3** Given no room has id 999, when Sam books room 999, then the API answers 404.
- **AC2.1.4** Given it is any day of the week, when Sam books Sunday 06:00–07:00, then the booking is accepted (no business hours).
- **AC2.1.5** Given the Book page form has a start date and time and an end date and time (the end date defaults to the start date), when Sam books 23:00 tonight to 00:30 tomorrow, then the booking is accepted.

### US2.2 Booking times follow the rules — Must Have
As Sam, I want the system to refuse booking times that break the rules, with a message that says why, so that I can correct them straight away.
Requirements: FR2.2, FR2.3, FR2.4, NFR2, NFR3

- **AC2.2.1** Given a free room, when Sam books 10:10–11:00, then the API answers 422 saying times must be on the quarter hour; 10:15–11:00 is accepted.
- **AC2.2.2** Given a free room, when Sam books 10:00–12:15 (more than 2 hours), then the API answers 422; 10:00–12:00 is accepted.
- **AC2.2.3** Given a free room, when Sam books with the end equal to or before the start, then the API answers 422.
- **AC2.2.4** Given the current time is 14:05, when Sam books today 14:00–15:00, then the API answers 422 saying a booking cannot start in the past.

### US2.3 A room is never double-booked — Must Have
As Sam, I want the system to refuse a booking that overlaps another booking of the same room, even if two people book at the same moment, so that I never find someone else in my room.
Requirements: FR2.5, FR6.5, NFR1

- **AC2.3.1** Given "Atlas" is booked 10:00–11:00, when Sam books "Atlas" 10:30–11:30, then the API answers 409 and the page says clearly that the room is already booked.
- **AC2.3.2** Given "Atlas" is booked 10:00–11:00, when Sam books "Atlas" 11:00–12:00, then the booking is accepted (touching is not overlapping).
- **AC2.3.3** Given "Atlas" is booked 10:00–11:00, when Sam books "Boreal" 10:00–11:00, then the booking is accepted.
- **AC2.3.4** Given two requests for overlapping slots of "Atlas" arrive at the same moment, when both are processed, then exactly one is stored and the other gets 409, on SQLite and on PostgreSQL.
- **AC2.3.5** Given an overlapping booking is inserted directly into the database (bypassing the API's checks), when the insert runs, then the database refuses it.

## 3. My bookings

### US3.1 See my bookings — Must Have
As Sam, I want to see my own bookings in time order, so that I know where my meetings are.
Requirements: FR3.1, FR6.4

- **AC3.1.1** Given Sam has bookings at 14:00 and 10:00 and Alex has one at 12:00, when Sam opens My bookings, then Sam sees only their two bookings, the 10:00 one first.
- **AC3.1.2** Given Sam has no bookings, when Sam opens My bookings, then the page says Sam has no bookings yet.
- **AC3.1.3** Given no `X-User` header, when `GET /api/bookings/mine` is called, then the API answers 400.

### US3.2 Cancel one of my bookings — Must Have
As Sam, I want to cancel one of my bookings, so that the room is free for others when my plans change.
Requirements: FR3.2

- **AC3.2.1** Given Sam owns booking 5, when Sam presses Cancel on it, then the API answers 204, the booking disappears from My bookings, and the slot can be booked again.
- **AC3.2.2** Given booking 6 belongs to Alex, when Sam cancels booking 6, then the API answers 403 and the booking stays.
- **AC3.2.3** Given no booking has id 999, when Sam cancels 999, then the API answers 404.

## 4. Availability (stretch)

### US4.1 See when a room is free on a day — Should Have
As Sam, I want to see a room's booked and free times for a day, so that I can pick a free slot without trial and error.
Requirements: FR7.1

- **AC4.1.1** Given "Atlas" is booked 10:00–11:00 on 2026-12-21, when Sam views "Atlas" for that day, then it shows booked 10:00–11:00 and free 00:00–10:00 and 11:00–24:00.
- **AC4.1.2** Given "Atlas" has no bookings that day, when Sam views it, then the whole day 00:00–24:00 is shown free.
- **AC4.1.3** Given a booking runs from 23:00 the day before to 00:30 that day, when Sam views that day, then 00:00–00:30 is shown booked (bookings are clipped to the day).
- **AC4.1.4** Given no room has id 999, when Sam asks for room 999's day, then the API answers 404.

### US4.2 Find a room that fits my group — Should Have
As Sam, I want to list the rooms that are big enough for my group and free at a given time, so that I can book one straight away.
Requirements: FR7.2

- **AC4.2.1** Given "Atlas" (10, free), "Cove" (6, free) and "Boreal" (12, booked 10:00–11:00), when Sam searches for 8 people at 10:00–11:00, then only "Atlas" is listed.
- **AC4.2.2** Given no room fits, when Sam searches, then the page says no room is free for that group and time.
- **AC4.2.3** Given a group size of 0 or a time that breaks the booking rules (US2.2), when Sam searches, then the API answers 422.

## 5. App health

### US5.1 Know the app is connected — Must Have
As Sam, I want to see whether the page can reach the booking service, so that I know whether my actions will work.
Requirements: FR5.1, FR6.6

- **AC5.1.1** Given the API is running, when `GET /api/health` is called, then it answers 200 with `{"status": "ok"}`.
- **AC5.1.2** Given the API answers the health check, when Sam opens the page, then the badge says "API connected".
- **AC5.1.3** Given the API is not reachable, when Sam opens the page, then the badge says "API not reachable".

## Dependencies and walking skeleton

- The walking skeleton U1 (team practice) covers US5.1, US1.1 and US1.2, plus the bookings table that US2.3 relies on.
- US2.1–US2.3 need a room to exist (US1.1). US3.1 and US3.2 need bookings (US2.1). US4.1 and US4.2 need rooms and bookings. Each story is testable on its own by creating its preconditions directly.

## INVEST notes

- Each story is one user goal with 3–5 acceptance criteria and fits within a day or two of work.
- The booking rules are split by rule (US2.2 time rules, US2.3 overlap) so each can be built test-first on its own.
- Out of scope, so no stories: removing rooms, editing rooms or bookings, sign-in, recurring bookings, calendar sync, mobile apps.
