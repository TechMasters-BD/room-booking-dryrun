# Observability Setup Questions

## Already decided

The unit monitoring designs (U1–U5 `monitoring-design.md`) and team.md (Deployment) settle most of this:

- **Who watches:** whoever is on the laptop, by hand. There is no paging, no cloud account and no dashboard service.
- **Health signal:** the Compose health checks (`docker compose ps`). `api` checks `GET /api/health` every 10 s and `db` runs `pg_isready` every 5 s.
- **Error signal:** 5xx lines in the API's request log (`docker compose logs api`), and any FAIL from `smoke_check.py`. A 409 or 422 is normal traffic.
- **Latency:** each request line ends with its time, for example `GET /api/health 200 1ms`. The budget is p95 < 200 ms (P1.1, NFR1.14 and NFR1.15).
- **Tracing:** none. There is one API process and one database, so a request never crosses a service boundary.

Seen on the live deploy (2026-12-18): the `api` health check writes a log line every 10 s. That's about 8,600 lines a day, and nothing limits how big the log grows.

The team's operation rules ask for SLOs with a percentage and a time window, alerts set below the point where an SLO breaks, and one health signal and one error-rate signal per service. The questions below fill those gaps.

## Question 1

What availability SLO should Room Booker have?

A. 99% of checks find the app working, during office hours (Mon–Fri 08:00–18:00, laptop time) over a rolling 30 days. That allows about 2 hours of downtime a month, which fits one laptop deployed by hand (Recommended)
B. 99.9% over a rolling 30 days, around the clock (about 43 minutes a month)
X. Other (please specify)

[Answer]: A

## Question 2

How should the SLO be measured and alerted, given that nobody is paged?

A. A small `backend/scripts/watch_health.py`, written test first, polls `http://localhost:8080/api/health` once a minute. It appends one line to `monitoring/health.log` (git-ignored) and prints a loud warning after 3 failures in a row. A person starts it next to the deploy, and `log-queries.md` shows how to work out the SLO from the log. The script is a code change, so it needs a small build step (Recommended)
B. By hand only: run `docker compose ps` and the smoke check at the start of each office day, and estimate the SLO from those notes. There is no code change
X. Other (please specify)

[Answer]: A

## Question 3

Should container logs be capped?

A. Yes. Add `logging: {driver: json-file, options: {max-size: "10m", max-file: "3"}}` to each service in `docker-compose.yml`, so each service keeps at most 30 MB, which is several days of API lines. This is a small deploy-config change, checked by CI's `compose config` (Recommended)
B. No, keep Docker's default (no limit). A person prunes the logs when the disk fills
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- **Watching:** by hand on the laptop. There is no paging, no dashboard service and no tracing, because there is one API process and one database.
- **SLO (Q1 = A):** 99% of minute checks find `/api/health` returning `{"status": "ok"}` through nginx, Mon–Fri 08:00–18:00 laptop time, over a rolling 30 days. The latency SLO stays at p95 < 200 ms (P1.1, NFR1.14, NFR1.15). It is spot-checked from the request log lines.
- **Measuring and alerting (Q2 = A):** add `backend/scripts/watch_health.py`, written test first, which polls once a minute and appends to `monitoring/health.log` (git-ignored). It prints a loud warning after 3 failures in a row, which is below the SLO breach point. A person starts it next to the deploy. Error-rate signal: 5xx lines in `docker compose logs api`. Health signals: the Compose health checks for `db` and `api`, and the poller for `web` through nginx.
- **Logs (Q3 = A):** cap each service at json-file 10 MB × 3 in `docker-compose.yml`.
- **Code changes:** the poller with its test, the Compose log cap, the `.gitignore` line for `monitoring/`, and a "Watching it" update in `docs/deploy.md`. AI-DLC makes them in this stage, test first, and runs `make verify` before redeploying, showing each command first.
- **Files to write:** `dashboards.md` (the terminal "dashboard"), `alarms.md`, `slo-config.md`, `log-queries.md`, `tracing-config.md` (none, and why), and `anomaly-config.md` (by-eye rules).

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
