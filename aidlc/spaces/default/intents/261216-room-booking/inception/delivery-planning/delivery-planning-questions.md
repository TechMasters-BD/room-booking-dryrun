# Delivery Planning — Questions

Inputs: `aidlc/spaces/default/intents/261216-room-booking/inception/units-generation/unit-of-work.md`, `unit-of-work-dependency.md`, `unit-of-work-story-map.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md`, team practices.

A Bolt is one build pass over one piece of the work, ending in something that runs. Already fixed by team practice: the first Bolt is the walking skeleton (U1, the thin end-to-end slice), and it must pass `make verify` before anything else starts. One Bolt per unit. The units: U1 skeleton, U2 Book a room, U3 My bookings, U4 Availability (stretch), U5 Packaging and CI. Allowed orders: U1 first; U2 and U5 after U1; U3 and U4 after U2.

## Q1. [Delivery lead] Order after the skeleton

A. Value and risk first: U2 Book a room (riskiest: no-overlap guard and concurrency, and the core value), then U3 My bookings, then U5 Packaging and CI, then U4 Availability (stretch, last so it can be dropped)
B. Deploy early: U5 Packaging and CI right after U1, then U2, U3, U4
X. Other (please specify)

[Answer]: A

## Q2. [Delivery lead] One at a time or side by side

A. One Bolt at a time on the mob laptop, each finished and committed on `main` before the next starts
B. Build independent Bolts side by side (for example U5 alongside U2)
X. Other (please specify)

[Answer]: A

## Q3. [Delivery lead] What worries you most

A. The database refusing overlapping bookings on both SQLite and PostgreSQL (tested early in U2, PostgreSQL proven in U5)
B. Running out of time before the core is done
C. Nothing in particular
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Five Bolts, one per unit, in this order: U1 Skeleton (walking skeleton, checked by `make verify`), U2 Book a room, U3 My bookings, U5 Packaging and CI, U4 Availability (stretch, last so it can be dropped)
- One Bolt at a time on the mob laptop, each finished and committed on `main` before the next starts; a person pushes
- Biggest worry: the database refusing overlapping bookings; tested first thing in U2 on SQLite, and on PostgreSQL in U5's Compose setup
- No outside team, API or approval blocks any Bolt; built by the AI developer with the mob reviewing

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
