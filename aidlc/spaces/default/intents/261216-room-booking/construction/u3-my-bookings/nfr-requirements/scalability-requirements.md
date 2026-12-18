# Scalability Requirements — U3 `u3-my-bookings`

Sources: `functional-spec.md` (U3 Functional Design), `requirements.md` (NFR5), U2's data-size expectation (NFR5.5: up to 50 rooms and 5,000 bookings), `contract-summary.md`.

| ID | Requirement | Pass check |
|---|---|---|
| NFR5.9 | The list has no paging: a user's not-yet-ended bookings stay small (tens) for one office; ended bookings are not returned (BR6.3), so the list does not grow with history | design review |
