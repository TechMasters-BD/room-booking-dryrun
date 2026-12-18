# Entities — U2 `u2-book-a-room`

Sources: `unit-of-work.md` (U2), `stories.md` (US2.1–US2.3), `contract-summary.md` (C1 `BookingCreate` / `Booking`, C2 `bookings`), `requirements.md` (FR2.1–FR2.6, FR4.1, FR6.1, FR6.3, NFR1, NFR3), U1 `entities.md` (Room, Booking table), answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

U2 adds no table and no column. It adds the no-overlap guard to the U1 `Booking` entity and defines two values that only live in requests: the caller's name and the booking request.

```yaml
entities:
  - name: Booking
    owner: u1-skeleton (table); u2-book-a-room (no-overlap guard)
    description: One reservation of one room by one named person for a time range
    attributes:
      - { name: id, type: integer, required: true, unique: true, notes: "assigned by the database" }
      - { name: room_id, type: integer, required: true, references: Room.id }
      - { name: user_name, type: text, required: true, min: 1, max: 100, notes: "trimmed X-User value; called user in the API" }
      - { name: start_at, type: local date-time, required: true, notes: "local office time, no zone, minutes 00/15/30/45, seconds 00" }
      - { name: end_at, type: local date-time, required: true, notes: "same format as start_at" }
    constraints:
      - "end_at > start_at (U1, schema step 1)"
      - "no two bookings of the same room overlap: a.start_at < b.end_at AND b.start_at < a.end_at is refused; touching ranges (a.end_at = b.start_at) are allowed (U2, schema step 2)"
    guard:
      postgresql: "exclusion constraint on room_id (equal) and the half-open range [start_at, end_at) (overlap); needs the btree_gist extension, created in schema step 2"
      sqlite: "triggers before insert and before update that refuse a row overlapping another row of the same room; SQLite serialises writers, so two requests cannot both pass"
    relationships:
      - { to: Room, cardinality: "many bookings to one room", direction: "Booking.room_id -> Room.id" }

values:
  - name: CallerName
    description: The name of the person using the page, sent as the X-User header on every call
    attributes:
      - { name: value, type: text, required: true, min: 1, max: 100, notes: "trimmed; exact match, case matters" }
    lives_in: "request header X-User; the browser session (sessionStorage) on the page side"
  - name: BookingRequest
    description: The body of POST /api/bookings
    attributes:
      - { name: room_id, type: integer, required: true }
      - { name: start, type: text, required: true, notes: "YYYY-MM-DDTHH:MM:SS, local office time" }
      - { name: end, type: text, required: true, notes: "same format" }
```

## Summary

- **Booking** already exists from U1 (step 1). U2 makes the database refuse overlaps of the same room, on both engines, as schema step 2.
- **CallerName** is the trimmed `X-User` value (1–100 characters); it becomes `user_name` on the booking.
- **BookingRequest** is what the Book page sends; the API answers with the C1 `Booking` shape (`id`, `room_id`, `room_name`, `user`, `start`, `end`).
