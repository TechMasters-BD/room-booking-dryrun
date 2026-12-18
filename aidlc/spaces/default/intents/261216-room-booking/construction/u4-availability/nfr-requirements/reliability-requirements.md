# Reliability Requirements — U4 `u4-availability`

Sources: `functional-spec.md` and `rules.md` (U4 Functional Design: W1–W4, BR9, BR10, BR11.3, review notes), `requirements.md` (NFR1 concurrency, NFR2 errors, NFR3 times, NFR4 one check, NFR5 persistence), `contract-summary.md` (C1 shared rules, `Slot`; C2), team practices (TDD, `make verify`).

| ID | Requirement | Pass / fail |
|---|---|---|
| NFR1.17 | U4 reads never block or weaken bookings: they use the existing read path `connect()` (as `list_rooms` and `list_bookings_for` do), never `write()` with its `BEGIN IMMEDIATE`, and the overlap guard alone decides a booking made from the finder (a 409 is shown and the row removed) | Test: a room listed by the finder, then booked by someone else, gives 409 on "Book this room" |
| NFR2.6 | Every U4 error is `{"detail": "<message>"}` with the status in `rules.md`; no input gives FastAPI's default 422 body or a 500 | Tests for each refusal in BR9.1–BR9.3, BR10.1, BR10.2, including missing parameters |
| NFR3.6 | Slot and search times are local office time `YYYY-MM-DDTHH:MM:SS` on SQLite and PostgreSQL; the day end is the next day at `00:00:00`; comparisons use the same stored time form as U2 and U3 | Tests on SQLite; the PostgreSQL check script compares one day view and one search |
| NFR3.7 | Day boundaries are calendar dates in naive local time: every day is 00:00 to the next 00:00, also on clock-change days (the deploy's `TZ`, for example Europe/London, only affects the server clock used for "not in the past", as in U2) | Test: 2027-03-28 and 2027-10-31 each return one free slot 00:00–24:00 when empty, and a 00:30–02:30 booking on 2027-03-28 is shown as stored |
| NFR4.5 | `make verify` passes with the U4 tests added; no existing assertion changes | `make verify` at the U4 checkpoint |
| NFR5.13 | The PostgreSQL check script (`pg_overlap_check.py`, run by CI's `postgres` job) gains a day-view clipping check and a finder touching-booking check | CI `postgres` job green |

Failure handling on the pages: a failed room list, day or search shows the API `detail` or "API not reachable" and leaves the page usable; nothing retries by itself.
