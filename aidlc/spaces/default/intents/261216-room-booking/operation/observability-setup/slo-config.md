# SLO Configuration — Room Booker

| SLO | SLI (how it is measured) | Target | Window | Source |
|---|---|---|---|---|
| **Availability** | share of `watch_health.py` checks (one a minute, `GET /api/health` through nginx on 8080) that return 200 `{"status": "ok"}` | **99%** | office hours, Mon–Fri 08:00–18:00 laptop time, rolling 30 days (about 2 h of downtime allowed per month) | Q1 = A |
| **Latency** | request time on the API's log line (`GET /api/... 200 4ms`) | **p95 < 200 ms** for every route | spot check: after each deploy and at each change to U1–U4 code (hand timing as in Build and Test) | P1.1, NFR1.14, NFR1.15 |
| **Correctness of the booking rule** | `pg_overlap_check.py` on the deploy | **PASS on every deploy** | each deploy | project.md Mandated; G5 |

**Measured:** `backend/.venv/bin/python backend/scripts/watch_health.py --report [--days 30]` prints the percentage, the counts, and whether 99% is met. Checks outside office hours are logged but not counted.

**Error budget:** about 1% of office-hour checks, roughly 2 hours a month. There is no automatic policy behind it. If `--report` shows the SLO NOT met, the mob looks at `monitoring/health.log` for the long FAIL runs and raises it at the next team check-in (Feedback & Optimization).

**Baseline:** the first measured run on 2026-12-18 gave 100.0% (5 of 5 checks), taken against the live `deploy-20261218-1212`. Build and Test gave the latency baseline: day view p95 4.9 ms, finder p95 5.7 ms.

## Sources

- `construction/u1-skeleton/nfr-design/performance-design.md`, `construction/u1-skeleton/nfr-design/reliability-design.md`
- `construction/u4-availability/infrastructure-design/monitoring-design.md`
- `construction/u5-packaging/infrastructure-design/monitoring-design.md`, `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `operation/deployment-execution/health-check-report.md`
- `operation/observability-setup/observability-setup-questions.md`
