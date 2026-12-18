# SLO Compliance Report — Room Booker

Report date: 2026-12-18, about 30 minutes after deploy `deploy-20261218-1212`.

| SLO (`slo-config.md`) | Target | Measured | Status |
|---|---|---|---|
| Availability, office hours (Mon–Fri 08–18), 30 days | 99% | 100.0%: 5 of 5 health checks OK (`watch_health.py --report`) | **Met, but too few checks.** The 5 checks come from the 5-second trial run; the poller hasn't run for an office day yet |
| Latency, every route | p95 < 200 ms, checked on each deploy (A5) | load test on PostgreSQL: p95 20–194 ms on all 8 routes (`performance-validation/test-results.md`) | **Met** |
| Errors | no 5xx answers | 0 lines with a 5xx status in the live API log (228 request lines since the deploy) | **Met** |

## Error budget

- 99% of a 30-day office-hours window is about 220 office hours, so the budget is about **2.2 hours of downtime**.
- **Used so far: 0.** The failed deploy attempt 1 was rolled back before release, and nobody was using the app at that point.
- Burn rate: none measured. A rate means something once the poller has run for at least one full office day.

## Gaps

- The poller has to be started by hand (runbook R6). Until it runs every office day, the availability figure stays thin.
- NFR1.4 (409 never 500 on a clash) fails on the live deploy until the fix is deployed (`drift-report.md`). It's no SLO breach yet, because no clash has happened: there are 0 5xx lines.

## Sources

- `operation/observability-setup/slo-config.md`, `operation/observability-setup/alarms.md`, `operation/observability-setup/dashboards.md`
- `operation/deployment-execution/deployment-log.md`
- `operation/performance-validation/test-results.md`
- `operation/incident-response/incident-plan.md`
