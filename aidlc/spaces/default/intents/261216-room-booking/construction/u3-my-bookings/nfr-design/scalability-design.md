# Scalability Design — U3 `u3-my-bookings`

Sources: `scalability-requirements.md` (NFR5.9) and `performance-requirements.md` (U3 NFR Requirements); `functional-spec.md` (U3 Functional Design).

- No paging: only not-yet-ended bookings are returned (BR6.3), so a user's list stays at tens of rows.
- No cache: every page load asks the API, so a cancel by another tab is seen on the next load.
