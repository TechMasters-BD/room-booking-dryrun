# Drift Report — Room Booker

There's no AWS Config here. Drift was checked by hand: the repository against the live Compose deploy, with `git` and `docker inspect`.

## Live deploy against `main`

| Check | Live | Repository | Drift? |
|---|---|---|---|
| Commit | `7727413` (tags `deployed`, `deploy-20261218-1212`) | HEAD `7727413` | none in committed code |
| Uncommitted changes | — | deadlock fix (`backend/roombooker/db.py`, `backend/tests/test_booking_db.py`, `backend/scripts/pg_overlap_check.py`); log cap (`docker-compose.yml`); poller (`backend/scripts/watch_health.py`, `backend/tests/test_watch_health.py`); `docs/deploy.md`; `.gitignore` (`backups/`, `monitoring/`); AI-DLC records | **yes: work not shipped** |
| Log driver | `local`, Docker's default | `json-file`, 10 MB × 3 | **yes, until the next deploy** |
| Restart policy | `unless-stopped` on all three | `unless-stopped` | none |
| Database image | `postgres:17.6` | `postgres:17.6` | none |
| Published port | web on `127.0.0.1:8080` only | `${WEB_BIND:-127.0.0.1}:8080` | none |
| `TZ` | America/New_York (the laptop's zone) | from `.env` | none (fixed at deploy attempt 2) |
| Schema version | 2 | `STEPS` has 2 | none |

## What closes it

The next cycle's first step:
1. Commit on `main`.
2. The person pushes.
3. Green CI.
4. Redeploy with `docs/deploy.md` (backup first).

After that:
- the `deployed` tag moves to the new commit;
- `docker inspect` shows `json-file` with `max-size 10m`;
- `pg_overlap_check.py` against the live database passes the same-slot check.

## Security notes

None of these changes touch secrets, published ports or access. The log cap only limits disk use. The room lock adds no new permission.

## Sources

- `operation/deployment-execution/deployment-log.md`
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/alarms.md`, `operation/observability-setup/slo-config.md`
- `operation/performance-validation/test-results.md`
- `operation/incident-response/incident-plan.md`
