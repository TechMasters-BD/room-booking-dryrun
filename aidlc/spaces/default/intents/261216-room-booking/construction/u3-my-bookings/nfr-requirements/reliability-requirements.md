# Reliability Requirements — U3 `u3-my-bookings`

Sources: `rules.md` (BR7.5–BR7.8) and `functional-spec.md` (U3 Functional Design), `requirements.md` (NFR1, NFR3, NFR5), `contract-summary.md`, the Functional Design review (time handling on PostgreSQL, the U2 fix order, the page after a 409).

| ID | Requirement | Pass check |
|---|---|---|
| NFR1.11 | After a cancel, the freed slot can be booked again at once, including by another user; the overlap guard does not remember deleted rows | test: book, cancel, book the same slot again → 201 |
| NFR3.5 | "Started" and "ended" compare against `api.now()` (the API machine's local time, as in U2), using the same stored time form as U2 on both databases; list times come back as `YYYY-MM-DDTHH:MM:SS` on SQLite and PostgreSQL | tests with a fixed clock; PostgreSQL by CI's `postgres` job |
| NFR1.12 | U2 fix: `POST /api/bookings` with `room_id` 2**70 or 0 answers 404 "Room not found.", never 500 or 422 | U2 regression test in `test_booking_api.py` |
| NFR1.13 | The page never offers Cancel on a booking the API has refused as started: after a 409 the row shows "In progress" and the detail text | Vitest |
| NFR4.4 | `make verify` passes with U3's tests added | `make verify` |
| NFR5.10 | No schema change beyond an index; older builds still run on the new schema (U2's rollback rule) | test: version stays as U2 left it, or index step added as step 3 |
