# Performance Requirements — U3 `u3-my-bookings`

Sources: `functional-spec.md` and `rules.md` (U3 Functional Design: BR6.x, BR7.x), `requirements.md` (NFR1–NFR5), `contract-summary.md` (`GET /api/bookings/mine`, `DELETE /api/bookings/{booking_id}`), U2's measured booking time (p95 13.8 ms with 5,000 bookings).

| ID | Requirement | Pass check |
|---|---|---|
| NFR1.9 | `GET /api/bookings/mine` and `DELETE /api/bookings/{id}` answer within 200 ms at the 95th percentile with 50 rooms and 5,000 bookings on the laptop | hand timing in Code Generation, as in U2 |
| NFR1.10 | The list query uses the `bookings.user_name` lookup with an index (`bookings_user_end` on `user_name, end_at`) so it does not scan every booking | schema check test; query plan read once by hand on SQLite |
