# Security Requirements — U3 `u3-my-bookings`

Sources: `rules.md` and `functional-spec.md` (U3 Functional Design), `requirements.md` (FR3.2 owner-only cancel, FR4.1 X-User, NFR2 error format; accepted limitation: no sign-in, trusted `X-User`), `contract-summary.md` (open question C1, closed by Q1 = A), the Functional Design review (403 vs 404 reveals which ids exist; ids must be ASCII digits), project rules (`project.md`: plain SQL, `{"detail"}` errors).

| ID | Requirement | Pass check |
|---|---|---|
| S3.1 | Every query binds values as parameters; the name and id never become SQL text | code review; a test with a name holding `'; DROP TABLE bookings; --` lists nothing and the table remains |
| S3.2 | A caller can list and cancel only bookings stored under their exact trimmed name (BR6.2, BR7.4) | tests for Sam vs Alex and Sam vs sam |
| S3.3 | The path id is accepted only as 1–10 ASCII digits with a value 1 … 2147483647; anything else (spaces, `+`, `_`, other scripts' digits, 0, too large) answers 404 "Booking not found." without a database call | tests for `" 5"`, `"+5"`, `"5_0"`, `"٥"`, `"0"`, `"2147483648"`, `"abc"` |
| S3.4 | Ownership, start check and delete happen in one write transaction, so nobody can cancel between the check and the delete (BR7.7) | concurrency test: two cancels of one booking → one 204, one 404 |
| S3.5 | Error bodies never contain another user's name or booking details | tests read the 403 body |
| S3.6 | Accepted: a 403 for someone else's booking and a 404 for an unknown id tell a caller which ids exist; this follows AC3.2.2 and the trusted-name limitation | recorded here |
| NFR2.5 | Every U3 error, including a bad path id, is JSON `{"detail": ...}`; FastAPI's own 422 for the path never appears | tests |
