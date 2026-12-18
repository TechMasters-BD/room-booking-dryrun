## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T13:59:02Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/functional-spec.md > DELETE /api/bookings/{booking_id} | The shared contract (contract-summary.md, DELETE /api/bookings/{booking_id}) lists only 204/400/403/404, and unit-of-work.md U3 lists "204; 403; 404". The new 409 "This booking has already started." (BR7.5) exists only in U3's own files. C1 is still open in the contract's open-questions table, and the contract also says non-numeric ids are an integer path (so a 422 would be expected), while BR7.2 answers 404. Nothing in the spec or traceability.json says the contract and unit-of-work.md will be updated, so U5's smoke check and any contract test would disagree with the code. | Add an explicit step to the spec: update contract-summary.md (add 409, document the 404 for non-numeric and out-of-range ids, close C1) and the U3 line in unit-of-work.md; or record that the contract is amended at Code Generation. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/functional-spec.md > POST /api/bookings (U2, small fix); rules.md BR7.8 | U3 changes U2's `read_booking` and error mapping. In api.py a `BookingInputError` subclass maps to 422, so the new `RoomOutOfRange` must be caught before the generic handler (or must not subclass it) to give 404. traceability.json marks BR7.8 "N/A" with no upstream AC, and the spec does not say which U2 tests are added. | State that `RoomOutOfRange` is handled ahead of the 422 handler (own exception or earlier except clause), and name the U2 regression test that is added (new test, no existing assertion changed). | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/rules.md > BR7.2 | "Not a whole number" is undefined. Python `int()` accepts " 5", "+5", "5_0" and non-ASCII digits, so `/api/bookings/+5` could behave differently from the rule's intent. | Define it as ASCII digits only (for example `str.isascii() and str.isdigit()`), then the 1 … 2147483647 range check. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/functional-spec.md > GET /api/bookings/mine | The SQL binds `now` directly. U2's db.py binds times through `_time_value()` (text on SQLite, datetime on PostgreSQL) and returns `_time_text()`. PostgreSQL rows come back as datetime, so output needs `_time_text` conversion. The spec says "bound parameters" and "same format on both" but not how. | Say that `list_bookings_for` and `cancel_booking` use `_time_value(now)` for comparisons and `_time_text` for the returned `start` and `end`; test on both engines (the overlap check for PostgreSQL already exists in CI). | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/functional-spec.md > Page states; rules.md BR8.3, BR8.5 | M4 has no "In progress" label and its error row lists only 403/404/400; the spec adds both without a mockup update. A row whose start passes while the page is open still shows Cancel, then a 409 shows its detail and the row stays and still offers Cancel. Rows that end stay listed until reload. | Note the mockup delta for M4 (In progress, 409). For a 409 on cancel, either refetch the list or turn the row into "In progress", so the page does not keep offering a Cancel that cannot work. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u3-my-bookings/functional-design/rules.md > BR7.4, BR7.5 | The 403 and 409 branches run on a booking row read inside `write()`. The order (404, then 403, then 409) means a stranger learns that someone else's booking exists (403 versus 404). This follows the contract and AC3.2.2, so it is not a defect, only worth recording as accepted. | Optionally record the 403/404 distinction as an accepted trade-off. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual cross-check of the six ACs (AC3.1.1 to AC3.2.3) against traceability.json | All six map to rules that exist in rules.md | Coverage is complete. |
| Manual check against api.py, bookings.py and db.py | `caller_name`, `write()`, `now()`, `_time_text` and `_time_value` all exist as the spec assumes; `/api/bookings/mine` (GET) and `/api/bookings/{id}` (DELETE) have different methods or paths, so there is no route clash; api.js `request()` handles a 204 (no JSON body) without error | The design fits U2's code; the gaps are in the contract and unit-of-work.md (Major) and in the details above. |

### Summary

The design is implementable: every AC is covered, the rule order and status codes are sound, and the code, SQL and page respect the project rules (JSON `{"detail"}` errors, only db.py touches the database, plain SQL, plain JS/CSS). The one thing to settle before approving is that the 409 and the 404-for-bad-id behaviour are not yet reflected in the shared contract and unit-of-work.md.
