# Anomaly Detection — Room Booker

There is no automatic anomaly detection, because there's no metrics store. These rules are read by eye from the API log and the poller log, using the queries in `log-queries.md`:

| Pattern | Normal | Anomaly | Likely meaning |
|---|---|---|---|
| 5xx lines (Q2) | none | any | a bug or the database is unreachable (alarm A3) |
| 409 on `POST /api/bookings` (Q5) | a few a day (two people want the same slot) | many in a short time from the same page | the page is retrying, or a client is broken |
| 409 on `DELETE /api/bookings/{id}` | rare | many | people try to cancel bookings that have started (U3 monitoring) |
| 422 "cannot start in the past" | rare | most bookings refused | the API's `TZ` doesn't match the laptop (the deploy attempt 1 failure); check `docker compose exec api date` |
| Slow lines (Q3) | none | any line at 200 ms or more | database or disk trouble, or a large day view |
| FAIL runs in `monitoring/health.log` (Q6) | none during office hours | any run of 3 or more | downtime; counts against the SLO |
| Requests per hour (Q4) | office-hours shape | traffic at night or at weekends | someone outside the office, if `WEB_BIND=0.0.0.0` |

**Who looks:** the person who deploys, once after each deploy and when alarm A1 fires.

## Sources

- `construction/u2-book-a-room/infrastructure-design/monitoring-design.md`, `construction/u3-my-bookings/infrastructure-design/monitoring-design.md`, `construction/u5-packaging/infrastructure-design/monitoring-design.md`
- `construction/u2-book-a-room/nfr-design/reliability-design.md`
- `construction/u5-packaging/nfr-design/security-design.md` (WEB_BIND)
- `operation/deployment-execution/deployment-log.md` (attempt 1)
