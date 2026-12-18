# Observability Design — U1 `u1-skeleton`

Sources: `observability-requirements.md` (U1 NFR Requirements), `functional-spec.md` (U1).

| Requirement | Design |
|---|---|
| O1.1 one line per request | a small middleware in `api.py` logs `METHOD path status 12ms` with Python `logging` to standard output |
| O1.2 full error for 500 | the 500 handler logs the traceback with `logger.exception` |
| O1.3 never logged | the middleware logs no body, no headers, no query string; `DATABASE_URL` is never logged |
| O1.4 health signal | `GET /api/health` plus the "API connected" badge; checked through nginx on 8080 in U5 |

Log level INFO by default. No metrics, tracing, dashboards or alerts: one laptop deploy watched by the mob.
