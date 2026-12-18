# Entities — U4 `u4-availability`

Sources: `unit-of-work.md` (U4: read-only, reuses the Bookings time rules), `components.md` (Availability owns no data; reads Room and Booking), `contract-summary.md` (C1 `Slot` and `Room` schemas; C2 tables `rooms` and `bookings`), `requirements.md` (FR7.1, FR7.2, NFR3), `stories.md` (US4.1, US4.2), answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

U4 adds no table and no column. It reads the two stored entities U1 and U2 own and builds three values that live only for one request.

```yaml
entities:
  - name: Room
    kind: stored (owned by Rooms, U1); read only here
    description: A meeting room.
    attributes:
      - { name: id, type: integer, required: true, unique: true, min: 1, max: 2147483647 }
      - { name: name, type: text, required: true, unique: true, constraints: "unique ignoring case (name_key)" }
      - { name: capacity, type: integer, required: true, min: 1 }
    relationships:
      - { to: Booking, cardinality: "1 to 0..*", direction: "Booking -> Room" }

  - name: Booking
    kind: stored (owned by Bookings, U2); read only here
    description: One person's hold on one room from a start to an end.
    attributes:
      - { name: id, type: integer, required: true, unique: true }
      - { name: room_id, type: integer, required: true, references: Room.id }
      - { name: user_name, type: text, required: true, constraints: "never sent by U4" }
      - { name: start_at, type: local date-time, required: true, constraints: "quarter hour" }
      - { name: end_at, type: local date-time, required: true, constraints: "after start_at, at most 2 hours later" }
    entity_constraints:
      - "no two bookings of the same room overlap; touching is allowed (database guard, U2)"
      - "a booking may cross midnight, so it can touch two days"

  - name: DayWindow
    kind: value (one request)
    description: The day asked for, from its 00:00 to the next day's 00:00.
    attributes:
      - { name: room_id, type: integer, required: true, min: 1, max: 2147483647 }
      - { name: date, type: calendar date, required: true, constraints: "YYYY-MM-DD; the next day must exist" }
      - { name: day_start, type: local date-time, derived: "date at 00:00:00" }
      - { name: day_end, type: local date-time, derived: "next day at 00:00:00" }

  - name: Slot
    kind: value (response item, contract C1 Slot)
    description: One stretch of the day, either free or one booking clipped to the day.
    attributes:
      - { name: start, type: local date-time, required: true, format: "YYYY-MM-DDTHH:MM:SS" }
      - { name: end, type: local date-time, required: true, format: "YYYY-MM-DDTHH:MM:SS", constraints: "after start; the day end is the next day at 00:00:00" }
      - { name: status, type: text, required: true, allowed: [free, booked] }
    entity_constraints:
      - "never carries who booked"

  - name: RoomSearch
    kind: value (one request)
    description: A group size and a time slot to find rooms for.
    attributes:
      - { name: people, type: integer, required: true, min: 1, max: 2147483647 }
      - { name: start, type: local date-time, required: true, constraints: "same rules as a booking (BR10.2)" }
      - { name: end, type: local date-time, required: true, constraints: "same rules as a booking (BR10.2)" }
    relationships:
      - { to: Room, cardinality: "1 to 0..*", direction: "RoomSearch -> matching Room" }
```

## Summary

- **Room** and **Booking** are read as they are stored; U4 changes neither and adds nothing to the schema.
- **DayWindow** is the room and date of a day view; its end is the next day at 00:00.
- **Slot** is what the day view returns: start, end and `free` or `booked`, never a name.
- **RoomSearch** is the group size and time of a room search; its times follow the booking rules, so a room found can be booked with the same times.
