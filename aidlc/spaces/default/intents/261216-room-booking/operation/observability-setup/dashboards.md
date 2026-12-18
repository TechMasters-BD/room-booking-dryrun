# Dashboards — Room Booker

There is no dashboard service. The "dashboard" is three terminals on the mob laptop, opened after each deploy (`docs/deploy.md`, "Watching it"):

| Terminal | Command | What to look at |
|---|---|---|
| 1. Health | `backend/.venv/bin/python backend/scripts/watch_health.py` | silent while healthy; WARNING / "OK again" lines (alarm A1) |
| 2. Requests | `docker compose logs -f api` | one line per request: method, path, status, time. A 5xx or a time over 200 ms stands out |
| 3. Status | `docker compose ps` (run when needed) | `db` healthy, `api` healthy, `web` running |

**Daily view:** `watch_health.py --report` gives the availability SLO.

**In the app:** the top-bar badge says "API connected" or "API not reachable", so any user can see whether the API is reachable.

**Golden signals:**

| Signal | Where |
|---|---|
| Latency | the time at the end of each API log line |
| Traffic | the API log lines per minute (log queries Q4) |
| Errors | 5xx lines (log queries Q2), and FAIL lines in `monitoring/health.log` |
| Saturation | not tracked. One laptop with a few office users; `docker stats` shows CPU and memory when wanted |

## Sources

- `construction/u5-packaging/infrastructure-design/monitoring-design.md`, `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `construction/u1-skeleton/nfr-design/performance-design.md`, `construction/u1-skeleton/nfr-design/security-design.md`
- `alarms.md`, `log-queries.md` (this folder)
