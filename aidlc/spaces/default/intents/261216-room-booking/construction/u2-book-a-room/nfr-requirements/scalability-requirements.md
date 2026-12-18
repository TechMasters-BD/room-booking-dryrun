# Scalability Requirements — U2 `u2-book-a-room`

Sources: `requirements.md` (NFR1, NFR5), U2 `functional-spec.md` (W3), U1 `scalability-requirements.md`, answers in `nfr-requirements-questions.md` (Q1 = A).

| ID | Requirement | Pass check |
|---|---|---|
| NFR1.4 | Two or more requests for overlapping slots of the same room at the same moment leave exactly one booking; every other request gets 409, never 500 | SQLite: pytest with two threads, 20 rounds, in `make verify`; PostgreSQL: the same test run by hand against the Compose database in U5 |
| NFR1.5 | Requests for different rooms, or touching slots of the same room, do not block or refuse each other | pytest |
| NFR5.5 | Expected size: up to 50 rooms and 5,000 bookings; no archiving or partitioning | none needed |

One API process. SQLite allows one writer at a time, which is enough for a team's room booking.
