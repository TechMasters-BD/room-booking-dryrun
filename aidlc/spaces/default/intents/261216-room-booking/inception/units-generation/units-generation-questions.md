# Units Generation — Questions

Inputs: `aidlc/spaces/default/intents/261216-room-booking/inception/domain-design/components.md`, `decisions.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md`.
Fixed by team practice: U1 is the walking skeleton (backend and frontend projects, Makefile with `make verify`, health route and "API connected" badge, all tables, create and list rooms API, Rooms page); `make verify` must pass at its checkpoint. Everything is one backend and one frontend deployed together with Docker Compose.

## Q1. [Architect] How the work after U1 is cut into units

A. Vertical feature slices, each with its API, its page and tests: U2 Book a room (booking API, rules, no-overlap constraint, Book page, "Who are you?" and the X-User header), U3 My bookings (list own, cancel, My bookings page), U4 Availability (stretch: day view and find a room)
B. By layer: one backend unit for all booking and availability endpoints, one frontend unit for all remaining pages
X. Other (please specify)

[Answer]: A

## Q2. [Architect] Where the Docker images, Compose file and CI workflow are built
The team deploys by hand with Docker Compose on the mob laptop after CI (`make verify` plus both images) is green.

A. A separate packaging unit U5 (Dockerfiles, `docker-compose.yml`, nginx config, GitHub Actions workflow) that depends only on U1, so it can be built alongside U2–U4
B. Inside U1, making the skeleton larger than the team defined it
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Five units:
  - U1 `u1-skeleton` (service): backend and frontend projects, Makefile with `make verify`, health route and badge, rooms and bookings tables, create and list rooms API, Rooms page
  - U2 `u2-book-a-room` (service): booking API with the time rules and the no-overlap constraint, Book page, "Who are you?" and the X-User header
  - U3 `u3-my-bookings` (service): list own bookings, cancel, My bookings page
  - U4 `u4-availability` (service, stretch): day view and find a room, API and pages
  - U5 `u5-packaging` (packaging): Dockerfiles, Compose file, nginx config, GitHub Actions workflow
- Dependencies: U2 and U5 depend on U1; U3 and U4 depend on U2; U5 has no tie to U2–U4, so it can be built alongside them
- All units deploy together as one backend and one frontend; the build order is chosen later in Delivery Planning

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
