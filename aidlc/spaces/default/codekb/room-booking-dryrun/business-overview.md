# Business Overview: Room Booker

## Purpose

Room Booker lets staff in one office book a meeting room for a time slot and see when rooms are free. It runs as a simple web page. Its core promise, from `docs/vision.md`, is that a room is never double-booked, even when two people book at the same moment.

It is a workshop application, built stage by stage with AI-DLC from `docs/vision.md` and `docs/technical-environment.md`. It has one deployed environment: Docker Compose on the team's mob laptop. It has no cloud account.

## Users

- **Staff** in one office, booking rooms for meetings of 2 to 20 people (`docs/vision.md`).
- **Operator**: the mob's driver deploys by hand, runs the smoke check, the health poller and backups (`docs/deploy.md`).

There is no sign-in. The page asks for the person's name, keeps it for the browser session, and sends it as the `X-User` header.

## Key Functionality

| Capability | Status | Where (see component-inventory.md) |
|---|---|---|
| Create and list rooms (name, capacity 1 to 1000; names unique ignoring case) | In scope, built | RoomsPage, RoomForm, `POST/GET /api/rooms` |
| Book a room (quarter hours, at most 2 hours, not in the past, may cross midnight) | In scope, built | BookPage, BookingForm, `POST /api/bookings` |
| Clear message when a room is taken (409) | In scope, built | API detail shown in the page's alert |
| See your own upcoming bookings and cancel one before it starts | In scope, built | MyBookingsPage, BookingRow, `GET /api/bookings/mine`, `DELETE /api/bookings/{id}` |
| See when a room is free on a given day | Stretch goal, built | DayPage, DaySlots, `GET /api/rooms/{id}/day` |
| Find a room that fits a group at a time, and book it | Stretch goal, built | FindPage, RoomFinder, `GET /api/rooms/available` |
| API health badge ("API connected") | Walking-skeleton rule | ApiBadge, `GET /api/health` |

Out of scope (vision): sign-in, recurring bookings, calendar sync, mobile apps, and removing rooms. The last one is confirmed by `docs/ui/README.md` and `docs/deploy.md`.

## Business Rules (summary)

- Bookings of one room never overlap. Touching bookings are allowed. The database enforces this on both SQLite (triggers) and PostgreSQL (exclusion constraint).
- Times are local office time, sent as ISO 8601 text with no zone.
- Every error is JSON `{"detail": "<message>"}`, and the page shows that text.
- Only the booking's owner (matched by the `X-User` name) can cancel it, and only before it starts.

The full rule list, with IDs, is in the code docstrings. See api-documentation.md for the messages.

## The UI Mockups (input to this intent)

`docs/ui/` holds three HTML mockups with PNG renders: Book a room, Rooms, My bookings. `docs/ui/README.md` says what to take from them:
- layout, spacing and a navigation bar on every page
- a palette: page `#F7F7F5`, cards `#FFFFFF`, borders `#E4E4E0`, text `#1A1A1A`, muted `#5F6368`, accent `#2F4AD0`, accent tint `#EEF1FC`, error `#B3261E` on `#FCEEEE`, success `#1E6B3A` on `#EAF5EE`
- the Inter font, weights 400 to 700

The README also gives a table of where `docs/vision.md` and `docs/technical-environment.md` win over the mockups: quarter hours, at most two hours, no room removal, no "Booked today" column, and the People filter and timeline treated as stretch features. How the mockups compare with today's UI is recorded once, in component-inventory.md under "Navigation today and the mockups".
