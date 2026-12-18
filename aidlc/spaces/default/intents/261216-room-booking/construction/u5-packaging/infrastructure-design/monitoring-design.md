# Monitoring Design — U5 `u5-packaging`

Sources: `security-design.md` (D7, D8, D10, D12), `infrastructure-specification.md` in this folder, `contract-summary.md` (C1), team Deployment practice (one laptop, deploy by hand, no paging).

This is a one-laptop workshop deploy: monitoring is what a person can see from the laptop, not dashboards or alerts.

| What | How it is seen |
|---|---|
| Containers up and healthy | `docker compose ps` shows `healthy` for `db` and `api`, and `running` for `web` |
| API log | `docker compose logs -f api`: the API's own one line per request (U1 O1.x) and "schema upgraded to version N" on start |
| API down | the page shows "API not reachable"; `/api/...` answers 503 `{"detail": "API not reachable."}`; `restart: unless-stopped` brings the API back, and nginx finds it again within 10 s |
| Database guard | `pg_overlap_check.py` PASS in CI on every push and once after each deploy |
| Deploy works | `backend/.venv/bin/python backend/scripts/smoke_check.py` prints PASS for: health `{"status": "ok"}`, rooms list is JSON, unknown `/api` path answers JSON `detail`, `/` serves the app, a past-start booking is refused (422), a future booking is made (201) |
| Time zone | `docker compose exec api date` matches the laptop's `date` |
| Data kept | after `docker compose restart`, rooms made earlier are still listed |

Health signal: the `api` health check. Error signal: 5xx lines in the API log and any FAIL in the smoke check.
