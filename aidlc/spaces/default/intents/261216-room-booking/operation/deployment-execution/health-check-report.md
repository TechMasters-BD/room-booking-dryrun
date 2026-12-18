# Health Check Report — Room Booker

## Attempt 1: `deploy-20261218-1159`

Command: `docker compose ps`, about 17 seconds after `up`.

| Service | Image | Status | Ports |
|---|---|---|---|
| db | postgres:17.6 | Up 16 s (healthy) | 5432/tcp, not published |
| api | room-booking-dryrun-api | Up 9 s (healthy) | 8000/tcp, not published |
| web | room-booking-dryrun-web | Up 3 s | 127.0.0.1:8080->8080/tcp |

All three services became healthy within the 2-minute limit. Only `web` is published, and only on 127.0.0.1, as designed.

**Time zone check (step 7), taken before the rollback as evidence:**

| Clock | Value |
|---|---|
| `docker compose exec -T api date` | Fri Dec 18 23:00:41 +06 2026 |
| `date` (laptop) | Fri Dec 18 12:00:41 EST 2026 |
| `date -u` | Fri Dec 18 17:00:41 UTC 2026 |

**Not Met:** the two clocks show the same instant but in different zones, so `TZ` in `.env` doesn't match the laptop.

**After the rollback:** `docker compose ps -a` shows no Room Booker containers, and the volume `room-booking-dryrun_pgdata` is kept.

## Attempt 2: `deploy-20261218-1212`. Healthy

| Check | Result |
|---|---|
| `docker compose ps` after `up` | api Up 10 s (healthy), db Up 30 s (healthy), web Up 3 s on `127.0.0.1:8080` |
| Time zone | api `Fri Dec 18 12:13:17 EST 2026`; laptop `Fri Dec 18 12:13:17 EST 2026`. Match |
| After `docker compose restart` | api healthy, db healthy, web up, all within 20 s |
| Recovery check | api stopped: 503 `application/json` `{"detail": "API not reachable."}`. api started and healthy after about 7 s: `{"status":"ok"}` on the first try; web not restarted |

**Watching it from now on:** `docker compose ps` and `docker compose logs -f api` (`docs/deploy.md`, "Watching it").

## Sources

- `operation/deployment-pipeline/cd-config.md` (steps 5 and 7)
- `operation/deployment-pipeline/rollback-runbook.md` §3
- `construction/build-and-test/test-results.md`
