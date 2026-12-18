# Log Queries — Room Booker

These are plain shell queries run from the workspace root. The API's request line looks like `2026-12-18 12:16:18,630 INFO GET /api/health 200 2ms`. Names are never logged (U3 security).

| # | Question | Command |
|---|---|---|
| Q1 | Availability SLO, last 30 days | `backend/.venv/bin/python backend/scripts/watch_health.py --report` |
| Q2 | Server errors today | `docker compose logs --since 24h api \| grep -E ' (5[0-9]{2}) [0-9]+ms$'` |
| Q3 | Slow requests (200 ms or more) | `docker compose logs --since 24h api \| grep -E ' [0-9]{3} ([2-9][0-9]{2}\|[0-9]{4,})ms$'` |
| Q4 | Requests per hour, without health checks | `docker compose logs --since 24h --no-log-prefix api \| grep -E '^[0-9]{4}-' \| grep -v '/api/health' \| cut -c1-13 \| sort \| uniq -c` (only the API's own request lines, not uvicorn's) |
| Q5 | Booking clashes (409) | `docker compose logs --since 24h api \| grep -E 'POST /api/bookings 409'` |
| Q6 | Downtime runs in the poller log | `grep -n FAIL monitoring/health.log` |
| Q7 | Schema upgrades and start-up | `docker compose logs api \| grep -E 'schema\|startup complete'` ("schema upgraded to version N" appears only on the start that upgrades) |

All seven were run against the live deploy on 2026-12-18. Q2, Q3 and Q5 found 0 lines, and Q4 found 7 request lines in hour 12.

**Retention:** each container log is capped at 3 × 10 MB (json-file, `docker-compose.yml`), which is several days of API lines. `monitoring/health.log` grows by about 1,440 lines (about 40 KB) a day. Clear it by hand when wanted, after taking a `--report`.

## Sources

- `construction/u1-skeleton/nfr-design/observability-design.md` (request line format)
- `construction/u2-book-a-room/infrastructure-design/monitoring-design.md`, `construction/u3-my-bookings/infrastructure-design/monitoring-design.md`, `construction/u5-packaging/infrastructure-design/monitoring-design.md`
- `construction/u3-my-bookings/nfr-design/security-design.md` (no names in logs)
- `slo-config.md` (this folder)
