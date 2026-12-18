# Observability Requirements — U4 `u4-availability`

Sources: `functional-spec.md` (U4 Functional Design), `requirements.md` (NFR2), `contract-summary.md` (C1), the request log line and error handler already in `backend/roombooker/api.py` (U1–U3).

| ID | Requirement | Pass / fail |
|---|---|---|
| O4.1 | Each U4 request writes the existing one-line request log (method, path, status, time taken); no new log format | Test reads the log line for a day view call |
| O4.2 | No `X-User` value appears in a U4 log line; the finder's own query values (people, times) may appear in the path | Test: a call with `X-User: Sam` logs no "Sam" |
| O4.3 | An unexpected error in a U4 route goes through the existing handler: logged with its stack once, answered 500 `{"detail": ...}` | Covered by the U1 handler test; no U4-specific handler |

No metrics, dashboards or alerts are added: the deploy has one machine and a person checks it by hand (team practice).
