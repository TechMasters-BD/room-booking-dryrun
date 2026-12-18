# Observability Requirements — U3 `u3-my-bookings`

Sources: `functional-spec.md` (U3 Functional Design), `requirements.md` (NFR2), U1's request log line (one line per request, method, path, status, time), `contract-summary.md`.

| ID | Requirement | Pass check |
|---|---|---|
| O3.1 | Both U3 endpoints appear in U1's one-line request log with method, path, status and time; nothing new is added | existing log test pattern |
| O3.2 | The log line never includes the `X-User` name | code review |
