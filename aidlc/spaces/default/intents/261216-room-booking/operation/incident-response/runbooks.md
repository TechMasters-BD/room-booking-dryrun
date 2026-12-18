# Runbooks — Room Booker

Run every command from the workspace root on the mob laptop. Every runbook ends the same way: **verify** that `smoke_check.py` passes and the page shows "API connected", then **escalate** following `escalation-matrix.md` if it isn't fixed within the time for its severity. The channels named are PLACEHOLDERS.

**Already automatic:**
- `restart: unless-stopped` restarts a container that crashes.
- nginx finds a recreated API again within 10 s.
- The API refuses to start, with one clear line, when its schema step fails.

Nothing else restarts things on its own. With one laptop, a person decides.

---

## R1. API down (A1 or A2; the page says "API not reachable"; nginx answers 503)

1. `docker compose ps`: is `api` up and healthy?
2. `docker compose logs --tail 50 api`: look for a traceback or a schema error.
3. If it is stopped: `docker compose start api`. If it is unhealthy: `docker compose restart api`. Wait until `docker compose ps` shows `api` healthy.
4. If it keeps failing after a deploy, follow R4 (bad deploy).
5. **Verify**, then **escalate**: this is a SEV1. Tell the mob in `#room-booker-team` and the users in `#room-booker-users` at once.

## R2. Database down (`db` unhealthy; the API answers 500 or 503)

1. `docker compose ps` and `docker compose logs --tail 50 db`.
2. `docker compose restart db`, then wait for `db` healthy. `api` reconnects on its next request; if it doesn't, run `docker compose restart api`.
3. If the log says the disk is full, follow R5. If it mentions corruption, follow R7.
4. **Verify**, then **escalate**: this is a SEV1. Tell both channels at once.

## R3. Wrong time zone (bookings refused as "in the past", or a smoke FAIL "API clock is ahead/behind")

1. `docker compose exec -T api date` and `date`. Do they show the same zone?
2. If not, the person who owns `.env` sets `TZ` to the laptop's zone (for example `America/New_York`). AI-DLC never opens `.env`.
3. `docker compose up -d`, which recreates `api` with the new `TZ`.
4. **Verify**, then **escalate**: this is a SEV2. Tell the mob, and tell the users if they were refused bookings.

## R4. Bad deploy (a deploy check fails, or errors start right after a release)

1. Roll back at once: `git checkout deployed`, then `docker compose up -d --build` (`operation/deployment-pipeline/rollback-runbook.md` §1).
2. Leave the failed commit untagged, and fix it on `main` test first, with green CI.
3. **Verify**, then **escalate**: SEV2, or SEV1 if the app was down. Tell the mob.

## R5. Disk full (the database or Docker can't write; `df -h` shows 100%)

1. `df -h`, then `docker system df`.
2. Free space safely. Remove old images with `docker image prune`. Old files in `backups/` can go too, but always keep the newest two.
3. Container logs are capped at 30 MB per service. `monitoring/health.log` grows by about 40 KB a day; clear it only after taking `watch_health.py --report`.
4. `docker compose restart`, then **verify**. **Escalate:** this is a SEV1 if the app was down.

## R6. Laptop rebooted or was shut down (the app is off; the poller is not running)

1. `docker compose ps`: the services should be back by themselves (`unless-stopped`) once Docker is running. If not, run `docker compose up -d`.
2. Start the poller again in its own terminal: `backend/.venv/bin/python backend/scripts/watch_health.py`.
3. **Verify.** The downtime counts against the SLO, so tell the mob how long the app was off.

## R7. Data damaged or lost (wrong or missing bookings; a bad schema step)

1. **Stop and escalate first.** This is a SEV1. Only the **workshop facilitator** decides on a restore, because it replaces every room and booking.
2. Tell users in `#room-booker-users` to hold bookings.
3. Once the facilitator approves, follow `operation/deployment-pipeline/rollback-runbook.md` §2: `docker compose down -v`, `docker compose up -d db`, restore the newest good file in `backups/`, then `docker compose up -d --build`.
4. **Verify.** Then tell users which bookings since the backup must be made again. With a backup every office morning, that's at most one office day (RPO).

## Daily: morning backup (RPO 1 office day)

At the start of each office day, the driver runs:

```bash
mkdir -p backups
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "backups/daily-$(date +%Y%m%d).sql"
```

The file must not be empty. Keep at least the newest two. This is also in `docs/deploy.md`, "Backup".

## Sources

- `operation/observability-setup/alarms.md`, `operation/observability-setup/dashboards.md`, `operation/observability-setup/log-queries.md`
- `construction/u2-book-a-room/nfr-design/reliability-design.md`, `construction/u1-skeleton/nfr-design/reliability-design.md`
- `construction/u5-packaging/nfr-design/security-design.md`, `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `operation/deployment-pipeline/rollback-runbook.md`, `operation/deployment-execution/deployment-log.md`
- `escalation-matrix.md`, `incident-plan.md` (this folder)
