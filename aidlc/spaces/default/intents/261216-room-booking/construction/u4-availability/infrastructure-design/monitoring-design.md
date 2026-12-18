# Monitoring Design — U4 `u4-availability`

Sources: `observability-design.md` (O4.1–O4.3), `performance-design.md` (budget), `reliability-design.md` (R2 error table), team practices (one machine, checked by hand; smoke check through nginx), U5 monitoring as built (request log line, `smoke_check.py`).

## Metrics & KPIs

| Metric | Source | Threshold | Why it matters |
|---|---|---|---|
| Day view latency | hand timing at the U4 checkpoint (400 calls, 50 rooms, 5,000 bookings) | p95 < 200 ms | NFR1.14 |
| Finder latency | same method | p95 < 200 ms | NFR1.15 |
| 5xx on U4 routes | `docker compose logs api` request lines | none expected | NFR2.6: every refusal is a 4xx JSON |

## Alerts

| Alert | Condition | Severity | Routes to |
|---|---|---|---|
| None added | — | — | the person running the deploy checks by hand (team practice) |

## SLIs / SLOs

| SLI | SLO target | Measurement window |
|---|---|---|
| Day view and finder p95 latency | < 200 ms | hand timing at each change to U4 code |
| U4 requests answered without 5xx | all, during the optional by-hand check | one deploy |

## Logs & Tracing

- The existing request log line (method, path, status, time) covers both routes; headers, including `X-User`, are never logged (O4.1, O4.2).
- Unexpected errors go to the U1 handler, logged once with the stack (O4.3).
- No tracing and no dashboard.
- Optional by-hand check after a deploy (not part of `smoke_check.py`): open Day on port 8080, pick a room, press Show and see the slots; open Find, search 1 person for a future quarter hour and see the rooms listed.
