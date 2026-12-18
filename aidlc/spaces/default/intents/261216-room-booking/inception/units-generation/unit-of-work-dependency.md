# Unit Dependencies — Room Booker

This file describes topology only. The build order is chosen in Delivery Planning.

## Edges

- U2 `u2-book-a-room` depends on U1 `u1-skeleton`: needs the projects, the Makefile, the `rooms` and `bookings` tables and the rooms API (a booking needs a room).
- U3 `u3-my-bookings` depends on U2 `u2-book-a-room`: its tests create bookings through the booking API and its page uses the name gate and X-User header.
- U4 `u4-availability` depends on U2 `u2-book-a-room`: reads bookings, reuses the time-rules module, and Find a room hands off to the Book flow.
- U5 `u5-packaging` depends on U1 `u1-skeleton`: packages the backend and frontend projects and runs `make verify` in CI.

```mermaid
graph TD
  U2[U2 u2-book-a-room] --> U1[U1 u1-skeleton]
  U3[U3 u3-my-bookings] --> U2
  U4[U4 u4-availability] --> U2
  U5[U5 u5-packaging] --> U1
```

Text alternative: arrows point from a unit to what it depends on. U2 and U5 depend on U1; U3 and U4 depend on U2. No cycles.

```yaml
units:
  - name: u1-skeleton
    kind: service
    depends_on: []
  - name: u2-book-a-room
    kind: service
    depends_on: [u1-skeleton]
  - name: u3-my-bookings
    kind: service
    depends_on: [u2-book-a-room]
  - name: u4-availability
    kind: service
    depends_on: [u2-book-a-room]
  - name: u5-packaging
    kind: packaging
    depends_on: [u1-skeleton]
```

## Integration points

| From | To | Integration |
|---|---|---|
| All units | U1 | shared files: `api.py` (routes under `/api`), `db.py` (only module touching the database), `styles.css`, `Makefile` |
| U2 | U1 | `rooms` table (room exists check); additive no-overlap constraint on the U1 `bookings` table |
| U3, U4 | U2 | `bookings` rows and the time-rules module; the X-User header and name gate in the frontend |
| U5 | U1 | builds images from `backend/` and `frontend/`; CI calls `make verify` |
| Web pages | API | HTTP JSON under `/api`, errors as `{"detail": ...}`, times as ISO 8601 without zone |

## Parallel development

- With no edge between them, U5 can be built at the same time as U2, U3 or U4.
- U3 and U4 have no edge between them and can be built at the same time once U2 is done.
- Each unit's tests must pass with its own code, the units it depends on, and the project as it stands.

## Walking skeleton

U1 `u1-skeleton` is first in every topological order and runs alone: `make backend` + `make frontend` show the Rooms page with "API connected", rooms can be created and listed, and `make verify` passes, before any later unit exists.
