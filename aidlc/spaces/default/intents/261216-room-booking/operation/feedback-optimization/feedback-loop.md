# Feedback Loop — Room Booker

What this first cycle learned, and what the next one should start from.

## Next cycle: first (Q1 = A)

1. **Ship the waiting work.** Commit on `main`; the person pushes; wait for green CI; redeploy with `docs/deploy.md`, backup first. This takes the deadlock fix (409, never 500, on a clashing booking) and the log cap live. Done when the `drift-report.md` checks all show no drift.
2. **Restore drill.** Restore the newest backup into a throwaway Compose project, and time it from `down` to a passing `smoke_check.py`. Done when the time is recorded against the 1-office-hour RTO.
3. **P1.2 browser check.** Open the Rooms page with 500 rooms and time it until the list shows. Done when it's under 1 s, or the gap is recorded.

## Backlog

| Item | When | Why |
|---|---|---|
| Paging for `GET /api/rooms` | the room count passes about 500, or the A5 spot check on it reaches 150 ms | slowest route: p95 194 ms with 500 rooms on a busy laptop |
| Replace the placeholder channels `#room-booker-team` and `#room-booker-users` | before real use | `escalation-matrix.md` |
| `make backup` and `make watch` shortcuts | when the manual steps get skipped (Q2 = A: manual for now) | cut daily toil |
| Start the poller automatically after a reboot | with the shortcuts | runbook R6 is manual today |

## What the next Ideation should hear

- **Timing-dependent checks can pass by luck.** The PostgreSQL concurrency check passed in CI and on the deploy, yet the load test found a deadlock in 4 of 20 pairs. The check now uses 4 bookers on the same slot over 50 rounds, and failed before the fix.
- **The laptop is shared.** Its load can double response times, so speed targets need headroom.
- **Time zones caught the first deploy.** The smoke check's clock comparison stopped it before release, and runbook R3 now covers it.
- **Nobody has used it in earnest yet.** There's no booking pattern to learn from. After two office weeks, re-run `watch_health.py --report` and the log queries in `operation/observability-setup/log-queries.md` (Q1–Q7) to see which rooms and hours are busiest, and whether people hit 409s often enough to need the finder earlier in the flow.

## Sources

- `slo-report.md`, `cost-analysis.md`, `drift-report.md` (this folder)
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/alarms.md`, `operation/observability-setup/slo-config.md`
- `operation/deployment-execution/deployment-log.md`
- `operation/performance-validation/test-results.md`
- `operation/incident-response/incident-plan.md`
- `feedback-optimization-questions.md` (Q1 = A, Q2 = A, summary confirmed)
