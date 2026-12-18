# Cost Analysis — Room Booker

**There is no cloud account** (team.md, Deployment), so AWS Cost Explorer, Trusted Advisor and right-sizing don't apply. The only cost is the mob laptop's resources.

| Item | Size now | How it grows | Cap |
|---|---|---|---|
| `room-booking-dryrun-api` image | 236 MB | a new image per deploy build; old ones stay until pruned | `docker image prune` (runbook R5) |
| `room-booking-dryrun-web` image | 82 MB | the same | the same |
| `room-booking-dryrun_pgdata` volume | 49 MB (mostly PostgreSQL's own files) | a few KB per 100 bookings | none needed at office size |
| `backups/` | 4.4 KB (1 file) | one file per deploy, plus one per office morning; each is KB-sized | keep the newest two at least (R5) |
| Container logs | uncapped `local` driver on the live deploy (Docker's default rotation) | the health check writes a line every 10 s | **30 MB per service** once the log cap is deployed |
| `monitoring/health.log` | 5 lines | about 40 KB per day with the poller running | clear after taking `--report` (R5) |

## Recommendations

1. Deploy the log cap (the next cycle's first step) so logs can't grow past 30 MB per service.
2. Run `docker image prune` after each deploy, once the new build is checked. Other projects use most of the laptop's 26 GB of images; Room Booker's share is about 320 MB.
3. Nothing to right-size: one API process and the default PostgreSQL settings handle the office load with headroom (`performance-validation/test-results.md`).

## Sources

- `operation/deployment-execution/deployment-log.md`
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/alarms.md`
- `operation/performance-validation/test-results.md`
- `operation/incident-response/incident-plan.md` (RPO, backups)
