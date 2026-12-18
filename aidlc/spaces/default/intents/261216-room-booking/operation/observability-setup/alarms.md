# Alarms — Room Booker

Nobody is paged. Alarms show in the terminal of the person on the mob laptop.

| # | Alarm | Condition | Severity | Where it shows | First step |
|---|---|---|---|---|---|
| A1 | Health down | `watch_health.py`: 3 failed checks in a row (about 3 minutes) | high | `WARNING: Room Booker health check failed 3 times in a row.` with a terminal bell; "health is OK again" when it recovers | `docker compose ps`, then the incident steps |
| A2 | Service unhealthy | `db` or `api` not `healthy` in `docker compose ps` | high | `docker compose ps` | `docker compose logs --tail 50 <service>` |
| A3 | Server errors | any 5xx line in `docker compose logs api` (500 from the API; 502, 503 or 504 from nginx) | medium | the API log | read the lines around it, and check A1 and A2 |
| A4 | Deploy check failed | any FAIL from `smoke_check.py` or `pg_overlap_check.py`, or "API connected" missing | high | the deploy terminal | roll back at once (`rollback-runbook.md`) |
| A5 | SLO at risk | `--report` below 99.5% part-way through the window | low | `watch_health.py --report` | look for long FAIL runs in `monitoring/health.log` |

**Set below the SLO breach point:** A1 fires after 3 minutes down. The 99% office-hours budget is about 2 hours a month, so the alarm comes long before the SLO is at risk. A5 warns at 99.5%, before the 99% target is missed.

**Every service has a health signal and an error signal:**

| Service | Health signal | Error signal |
|---|---|---|
| `web` (nginx) | `watch_health.py` through port 8080 (A1) | 502, 503 or 504 answers (A1 detail, A3) |
| `api` | Compose health check on `/api/health` (A2) | 5xx request lines (A3) |
| `db` | Compose `pg_isready` health check (A2) | the API's 503 / 500 lines when it can't reach the database (A3), and `docker compose logs db` |

## Sources

- `construction/u1-skeleton/infrastructure-design/monitoring-design.md` … `construction/u5-packaging/infrastructure-design/monitoring-design.md`
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `construction/u2-book-a-room/nfr-design/reliability-design.md`, `construction/u5-packaging/nfr-design/security-design.md`
- `operation/deployment-pipeline/rollback-runbook.md`
- `slo-config.md` (this folder)
