# Contract Design — Questions

Inputs: `aidlc/spaces/default/intents/261216-room-booking/inception/units-generation/unit-of-work.md`, `unit-of-work-dependency.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/domain-design/components.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`.
Already fixed: synchronous HTTP JSON under `/api`; errors are `{"detail": "<message>"}`; times are ISO 8601 local without a zone; the shared database schema is owned by U1 and extended by U2.

## Q1. [Architect] Routes and the end of the day for availability (U4)

A. `GET /api/rooms/{room_id}/day?date=YYYY-MM-DD` returns slots whose end of day is written as the next day at 00:00 (`2026-12-22T00:00:00`), keeping every time a valid ISO 8601 value; `GET /api/rooms/available?people=N&start=...&end=...` for the room finder
B. Same routes, but the day end is written as `24:00` (not valid ISO 8601)
X. Other (please specify)

[Answer]: A

## Q2. [Architect] Versioning and breaking changes
One frontend and one backend ship together from the same commit.

A. No version in the path; only additive changes (new fields, new routes); clients ignore unknown fields; a breaking change needs both sides changed in the same commit
B. Version prefix `/api/v1/...` from the start
X. Other (please specify)

[Answer]: A

## Q3. [Architect] How the X-User name is matched
Open from requirements and user stories reviews: are "Sam" and "sam" the same person?

A. Trim spaces, then match exactly (case matters); the page always sends the name as typed and trimmed
B. Trim spaces and match ignoring case
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Availability routes: `GET /api/rooms/{room_id}/day?date=YYYY-MM-DD` and `GET /api/rooms/available?people=N&start=...&end=...`; the end of a day is written as the next day at 00:00 so every time stays valid ISO 8601
- No version in the path; only additive changes; clients ignore unknown fields; a breaking change updates frontend and backend in the same commit
- X-User is trimmed, then matched exactly (case matters)
- Contracts: the HTTP JSON API (backend to web pages and the deploy smoke check) and the shared database schema (U1 owns it, U2 adds the no-overlap guard)

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
