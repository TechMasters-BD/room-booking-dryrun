# Functional Design Questions — U1 `u1-skeleton`

Sources: `unit-of-work.md`, `unit-of-work-story-map.md`, `stories.md` (US1.1, US1.2, US5.1), `requirements.md`, `components.md`, `contract-summary.md`.

Already settled upstream: health is a shallow check; rooms are listed by name; errors are `{"detail": ...}`; capacity is a whole number of at least 1; a duplicate name is 409; times are ISO 8601 local time without a zone. U1 creates both tables; U2 adds the no-overlap guard to `bookings`.

## Q1. [Architect] How booking times are stored in the `bookings` table

A. As a real timestamp type without a zone on PostgreSQL, and as fixed-width ISO text (`YYYY-MM-DDTHH:MM:SS`) on SQLite, so text comparison equals time order on SQLite and the PostgreSQL range guard can use timestamps (Recommended)
B. As ISO text on both databases
C. As whole minutes since 1970 (an integer) on both databases
X. Other (please specify)

[Answer]: A

## Q2. [Architect] When two room names count as the same

A. Trim spaces, then compare ignoring upper and lower case: "Atlas", " atlas " and "ATLAS" are the same name (409); the name is stored as typed after trimming (Recommended)
B. Trim spaces, then compare exactly: "Atlas" and "atlas" are two rooms
X. Other (please specify)

[Answer]: A

## Q3. [Architect] How the tables are created

A. The API creates any missing table when it starts (create-if-missing statements in `db.py`); later units only add, never alter or drop (Recommended)
B. A separate `make migrate` step the person runs before starting the API
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Booking times: a timestamp without zone on PostgreSQL, fixed-width ISO text `YYYY-MM-DDTHH:MM:SS` on SQLite; the API always speaks ISO text
- Room names: trimmed, then compared ignoring case for the "name taken" 409; stored as typed after trimming; an all-spaces name is empty (422)
- Tables: the API creates any missing table on start; later units only add
- U1 builds: health route, both tables (bookings without the overlap guard, which U2 adds), create and list rooms (sorted by name), the top bar with the API badge, and the Rooms page; no name entry and no booking routes

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
