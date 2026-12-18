# Story to Unit Map — Room Booker

| Story | Unit IDs | Directories |
|---|---|---|
| US1.1 | U1 | u1-skeleton |
| US1.2 | U1 | u1-skeleton |
| US2.1 | U2 | u2-book-a-room |
| US2.2 | U2 | u2-book-a-room |
| US2.3 | U2 | u2-book-a-room |
| US3.1 | U3 | u3-my-bookings |
| US3.2 | U3 | u3-my-bookings |
| US4.1 | U4 | u4-availability |
| US4.2 | U4 | u4-availability |
| US5.1 | U1; U5 | u1-skeleton; u5-packaging |

Reached through: every story is reached through the web pages in `mockups.md`, built by the unit on its row.

## Cross-cutting rows

- US5.1 spans U1 (health route and badge in development) and U5 (the same check through nginx on port 8080 in the deploy).
- Error format (NFR2), time format (NFR3) and `make verify` (NFR4) apply to every unit.

## Screens and their units

| Mockup | Built by |
|---|---|
| M0 Top bar and API badge | U1 (links added by each unit as its page lands; name and Change link by U2) |
| M1 "Who are you?" | U2 |
| M2 Rooms | U1 |
| M3 Book | U2 |
| M4 My bookings | U3 |
| M5 Day view | U4 |
| M6 Find a room | U4 |

## Order inside each unit (tests first)

- U1: health route, then tables and rooms API, then ApiBadge, then Rooms page, then `make verify`.
- U2: time-rules module, then no-overlap constraint, then `POST /api/bookings`, then NameGate and X-User, then Book page.
- U3: `GET /api/bookings/mine`, then `DELETE`, then My bookings page.
- U4: day slots, then room finder, then both pages.
- U5: Dockerfiles, then Compose file, then CI workflow, then smoke check.

## Coverage check

All 10 stories have a unit; every unit (U1–U5) has at least one row.
