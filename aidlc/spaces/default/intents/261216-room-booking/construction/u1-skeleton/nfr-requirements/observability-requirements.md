# Observability Requirements — U1 `u1-skeleton`

Sources: `requirements.md`, `functional-spec.md` (U1), team deployment practice, answers in `nfr-requirements-questions.md` (Q3 = A).

| ID | Requirement | Detail |
|---|---|---|
| O1.1 | One log line per request on standard output | method, path, status, time taken in ms |
| O1.2 | Full error for every 500 | logged with its traceback; never sent to the caller (NFR2.2) |
| O1.3 | Never logged | request bodies, `X-User` values, `DATABASE_URL` |
| O1.4 | Health signal | `GET /api/health` and the "API connected" badge are the smoke check (deploy check via nginx on 8080 in U5) |

No metrics, tracing, dashboards or alerts: one laptop deploy watched by the mob.
