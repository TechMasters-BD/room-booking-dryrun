# Smoke Test Results — Room Booker

## Attempt 1: `deploy-20261218-1159` (commit `7727413`). FAIL

Command: `backend/.venv/bin/python backend/scripts/smoke_check.py` (exit 1)

```
Smoke check of http://localhost:8080 at laptop time 2026-12-18 12:00:32
Test room: smoke-20261218-120032-ryji
PASS health: {"status": "ok"}
PASS rooms: 0 rooms listed
PASS json errors: 404 {"detail": "Not Found"}
PASS page: app page served
PASS test room: created smoke-20261218-120032-ryji
PASS past start refused: 11:45 refused as past
FAIL future start booked: 12:15 refused as past: API clock is ahead of the laptop's
```

| Target | Result |
|---|---|
| AC5.1.1: health `{"status": "ok"}` through nginx on port 8080 | Met in this attempt |
| NFR2.4: API errors stay JSON through nginx | Met in this attempt (404 with `detail`) |
| NFR3.4: the API uses the laptop's time zone | **Not Met**: the container runs at UTC+6 and the laptop at EST |
| AC5.1-deploy as a whole | Not Met, because the smoke check failed |
| "API connected" seen in a browser | not reached |
| `pg_overlap_check.py` on the deploy | not reached |
| NFR5.8: data survives a restart | not reached |

## Attempt 2: `deploy-20261218-1212` (commit `7727413`). PASS

Command: `backend/.venv/bin/python backend/scripts/smoke_check.py` (exit 0)

```
Smoke check of http://localhost:8080 at laptop time 2026-12-18 12:13:12
Test room: smoke-20261218-121312-jpyx
PASS health: {"status": "ok"}
PASS rooms: 1 rooms listed
PASS json errors: 404 {"detail": "Not Found"}
PASS page: app page served
PASS test room: created smoke-20261218-121312-jpyx
PASS past start refused: 11:45 refused as past
PASS future start booked: 12:30 booked
```

`pg_overlap_check.py` on the deploy printed: `PASS: direct overlapping insert refused; 20 concurrency rounds left one booking each; 20 double-cancel rounds cancelled once each; list times are YYYY-MM-DDTHH:MM:SS; day view clips a booking from the day before to 00:00; finder lists a room whose booking only touches the search`

## Open targets from Build and Test, now

| Target | Verdict | Evidence |
|---|---|---|
| AC5.1-deploy (AC5.1.1–AC5.1.3) | **Met** | smoke check all PASS; the person saw "API connected" |
| NFR2.4: API errors stay JSON through nginx | **Met** | 404 `{"detail": "Not Found"}`, and 503 `{"detail": "API not reachable."}` with the API stopped |
| NFR3.4: the API uses the laptop's `TZ` | **Met** | api and laptop both `12:13:17 EST`; past and future booking rules agree |
| NFR5.8: data survives a restart | **Met** | after `docker compose restart`, both `smoke-` rooms are still listed |
| S5.1: `.env.example` gives every Compose variable | **Met** | CI run 50343946563 on `7727413` succeeded, including the `.env.example` check. An earlier run failed it while the file was empty |
| NFR5.7-PG; the browser-only checks P1.2, S2.6, S2.7, NFR1.13, S4.4 | still Unverified | not covered by this deploy, except that "API connected" was seen |

## Sources

- `operation/deployment-pipeline/cd-config.md` (steps 6–9)
- `construction/ci-pipeline/quality-gates.md` (G8)
- `construction/build-and-test/test-results.md`
