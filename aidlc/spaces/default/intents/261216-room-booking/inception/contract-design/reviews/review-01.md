## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T07:51:46Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > C2 Shared database schema, bookings columns | C2 lists `start_at` and `end_at` but gives no column types or stored time format. U1 creates the `bookings` table, and U2 later adds the overlap guard. The guard design depends on that choice. A SQLite trigger comparing text only works if every stored value has one fixed ISO format. A PostgreSQL exclusion constraint needs a timestamp or range type, and its `room_id` equality needs the `btree_gist` extension. The column names also differ from upstream: `unit-of-work.md` and `components.md` say `start` and `end`. | Pin the column types and stored format in C2. For example, say whether times are ISO text with `00` seconds on SQLite and `timestamp` on PostgreSQL. Name the extension the PostgreSQL guard needs. Add a note that `start_at` and `end_at` replace the upstream names. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > Open questions (clock for "no past start") | The clock rule for FR2.4 is left open. It affects the observable 422 behaviour that C1 promises, and `/api/rooms/available` reuses it. The "local office time" zone of the server is also unstated. | Decide whether start equal to now is allowed. Decide which clock and zone the server uses. Record both in C1 shared rules rather than leaving them to U2 Functional Design. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > C1 shared rules, Times; BookingCreate, Slot and `available` schemas | The shared rule says times use seconds `00`. The schemas declare `start` and `end` as plain strings, with no format. It is unstated whether `2026-12-21T10:15` (no seconds), a trailing `Z` or an offset is accepted or refused with 422. | State the accepted input format and say malformed or zoned values are 422. Add `format` or `pattern` to the time schemas. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > C1 paths `/api/bookings` POST and DELETE | When several failures apply at once, the response order is not defined. For example, a blank X-User with an unknown room, or a past start with an unknown room, could be 400, 404 or 422. Tests written first could disagree. | Add one line giving the check order. For example: 400 for X-User, then 422 for validation, then 404 for the room, then 409. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > Open questions (cancelling past bookings) | The open question on cancelling past or in-progress bookings affects the DELETE contract, since a refusal needs a new status code. It is currently left to U3. | Decide now, or state that the DELETE contract allows any own booking. Say that a later refusal would be an additive 4xx. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/contract-design/contract-summary.md > C1 paths (no 5xx), and shared rule on `/api/rooms/available` ordering | An unexpected server error or database failure has no documented body, although the contract says every error is `{"detail": ...}`. The rule that `available` is declared before `{room_id}` routes is also unnecessary today, because no `/api/rooms/{room_id}` route exists. It is harmless but misleading. | Add a generic 500 `{"detail": ...}` response. Reword the ordering rule as a precaution, or drop it. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none listed or run | n/a | I checked by reading. Every path in the contract matches a route in `unit-of-work.md` and `components.md`. Every route has an owning unit. Status codes match FR1 to FR5 and FR7. The error shape matches NFR2 and the times match NFR3. No cycles in the contract set. |

### Summary

The contract set is coherent and traceable to the requirements and units. The main gap is that the C2 schema leaves out column types and the time format, and U2's cross-engine overlap guard depends on them. The other items are minor clarifications that the human can decide before approving.
