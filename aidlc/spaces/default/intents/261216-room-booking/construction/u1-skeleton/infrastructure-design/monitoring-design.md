# Monitoring Design — U1 `u1-skeleton`

Sources: `observability-design.md` and `performance-design.md` (U1 NFR Design), `functional-spec.md` (U1), team Deployment practice.

U1 runs on the mob laptop; the people watching the terminal are the monitoring.

## Metrics & KPIs

| Metric | Source | Threshold | Why it matters |
|---|---|---|---|
| Request time per call | request log line (`... 12ms`) | under 200 ms for U1 routes | P1.1 |
| 5xx responses | request log line status | zero during the checkpoint demo | NFR2.2, NFR5.4 |
| `make verify` result | terminal | must pass | NFR4.1 |

## Alerts

| Alert | Condition | Severity | Routes to |
|---|---|---|---|
| none | — | — | the mob reads the terminal; no alerting in U1 |

## SLIs / SLOs

| SLI | SLO target | Measurement window |
|---|---|---|
| Badge shows "API connected" while the API runs | always | the checkpoint demo |
| U1 call time | ten calls of each route, each under 200 ms | the checkpoint, by hand |

## Logs & Tracing

Logs go to standard output of `make backend`: one line per request, full traceback for a 500, never bodies, `X-User` or `DATABASE_URL`. No aggregation, tracing or dashboards in U1. The deploy smoke check through nginx on 8080 is added in U5.
