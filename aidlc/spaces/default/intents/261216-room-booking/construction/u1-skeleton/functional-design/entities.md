# Entities — U1 `u1-skeleton`

Sources: `components.md` (Room owned by Rooms, Booking owned by Bookings), `contract-summary.md` (C2 shared schema), `requirements.md` (FR1.1, FR1.2, NFR3, NFR5), answers in `functional-design-questions.md` (Q1 = A, Q2 = A, Q3 = A).

U1 creates both tables (team skeleton practice). The Booking entity is created empty here; its rules and the no-overlap guard arrive in U2.

```yaml
entities:
  - name: Room
    owner_component: Rooms
    description: A meeting room people can book
    attributes:
      - name: id
        type: integer
        required: true
        unique: true
        constraints: [assigned by the database, never reused by the API]
      - name: name
        type: text
        required: true
        unique: true
        constraints:
          - stored trimmed of leading and trailing spaces
          - at least 1 character after trimming
          - unique ignoring upper and lower case (BR1.3)
      - name: capacity
        type: integer
        required: true
        min: 1
        constraints: [whole number, no fractions]
    entity_constraints:
      - no two rooms whose names are equal ignoring case (enforced by the database)
    relationships:
      - target: Booking
        cardinality: one-to-many
        direction: a Room has zero or more Bookings
    lifecycle: created only; never edited or removed (out of scope)

  - name: Booking
    owner_component: Bookings
    description: A room held by one person for one time slot (table created in U1, used from U2)
    attributes:
      - name: id
        type: integer
        required: true
        unique: true
      - name: room_id
        type: integer
        required: true
        references: Room.id
      - name: user_name
        type: text
        required: true
        constraints: [the trimmed X-User value; called "user" in the API]
      - name: start_at
        type: local date-time without zone
        required: true
        constraints:
          - stored per BR3.3 (timestamp on PostgreSQL, ISO text YYYY-MM-DDTHH:MM:SS on SQLite)
          - called "start" in the API
      - name: end_at
        type: local date-time without zone
        required: true
        constraints: [stored per BR3.3, called "end" in the API]
    entity_constraints:
      - end_at is after start_at (database check, U1)
      - no overlap for the same room (added by U2; touching is allowed)
    relationships:
      - target: Room
        cardinality: many-to-one
        direction: each Booking is for exactly one Room
```

## Summary

| Entity | Owner | Key attributes | Created in U1 | Used from |
|---|---|---|---|---|
| Room | Rooms | id, name (unique ignoring case), capacity ≥ 1 | yes, with routes | U1 |
| Booking | Bookings | id, room_id, user_name, start_at, end_at | table only | U2 |
