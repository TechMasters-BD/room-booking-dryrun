# User Stories — Story Plan and Questions

## Story plan

- **Personas**: drawn from the vision ("staff in one office who book rooms for meetings of 2 to 20 people"); Q1 settles how many.
- **Format**: "As a [persona], I want [goal], so that [benefit]", INVEST, 3–6 Given/When/Then acceptance criteria each, stable `US{group}.{seq}` and `AC{group}.{seq}.{n}` IDs.
- **Prioritization**: MoSCoW per story. Core vision scope is Must Have; Q3 settles the stretch goals.
- **Breakdown**: Q2 settles the approach.
- **Source**: `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md` (FR1–FR7, NFR1–NFR5).

## Q1. [Product owner] Who the stories are written for
The vision names one user group, "staff in one office", and anyone can create rooms (there is no sign-in or admin role).

A. One persona: office staff member who books rooms and also sets up rooms
B. Two personas: a staff member who books rooms, and an office organiser who sets up rooms (same permissions, different goals)
X. Other (please specify)

[Answer]: A

## Q2. [Product owner] How the stories are grouped
This affects how easily stories map onto the build units (the walking skeleton U1 holds the health badge, rooms API and Rooms page).

A. By feature area: rooms, booking, my bookings, availability (stretch), app health
B. By user journey: set up, book, manage, find
X. Other (please specify)

[Answer]: A

## Q3. [Product owner] Priority of the stretch goals
You made both stretch goals requirements (FR7.1 free times for a day, FR7.2 find a fitting room), planned after the core.

A. Should Have: planned, built after all Must Have stories
B. Could Have: built only if time remains after the core
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- One persona: an office staff member who books rooms and also sets up rooms
- Stories grouped by feature area: rooms, booking, my bookings, availability (stretch), app health
- The two stretch goals (free times for a day, find a fitting room) are Should Have, built after all Must Have stories; everything else in the core vision is Must Have
- Plan: about 9–11 stories, each with 3–6 Given/When/Then acceptance criteria traced to the requirements

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
