# Risk and Sequencing Rationale — Room Booker

A **Bolt** is one build pass over one piece of the work, ending in something that runs. The **walking skeleton** is the thinnest slice that runs end to end through every layer (Cockburn).

## Heuristic

Walking skeleton first (team practice), then **risk and value first** (Q1 = A): the Bolt carrying the biggest unknown and the core value goes next, and the stretch goal goes last so it can be dropped. No formal scoring model was used; with five small Bolts and one mob the order is clear without one.

| Order | Bolt | Why here |
|---|---|---|
| 1 | B1 U1 skeleton | Team practice; proves the stack and `make verify` before features |
| 2 | B2 U2 book a room | Highest risk (database overlap guard, concurrency, the team's top worry, Q3 = A) and the core value of the vision |
| 3 | B3 U3 my bookings | Completes the core vision (see and cancel) |
| 4 | B4 U5 packaging | Proves PostgreSQL and the overlap guard there; needed before the first deploy |
| 5 | B5 U4 availability | Stretch (Should Have); nothing depends on it, so it can be dropped |

## Deviation from the unit dependencies

None. Every Bolt comes after the units it depends on (U2 and U5 after U1; U3 and U4 after U2). U5 could start right after U1; it is placed after U3 by choice so the core is done first.

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Overlap guard differs between SQLite and PostgreSQL | Medium | High | Database-level test first in B2 on SQLite; the same tests run on PostgreSQL in B4 |
| Stored time format breaks the overlap comparison | Medium | High | Fix one stored format and column types in U1/U2 Functional Design (contract review R-01) |
| Clock and "start in the past" boundary unclear | Medium | Low | Decide in U2 Functional Design; inject the clock so tests control "now" |
| Time runs out | Medium | Medium | Stretch Bolt last; each Bolt lands a working app |
| Check order (400/422/404/409) inconsistent | Low | Low | Fix the order in U2 Functional Design before writing tests |
