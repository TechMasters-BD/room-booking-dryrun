# Deploying Room Booker on the mob laptop

One deploy, by hand, with Docker Compose: PostgreSQL, the API, and nginx serving the app on
port 8080. Deploy only after the work is on `main` and CI is green. Docker is for this deploy
only; local development stays `make backend` and `make frontend`.

## Prerequisites

- Docker with Docker Compose.
- `make setup` has run once in this clone. The smoke check runs with the backend's own venv
  (`backend/.venv`), where `httpx` is already installed.

## First time only: `.env`

```bash
cp .env.example .env
```

Edit `.env` (it is git-ignored; never commit it):

| Name | Value |
|---|---|
| `POSTGRES_USER` | `roombooker` |
| `POSTGRES_DB` | `roombooker` |
| `POSTGRES_PASSWORD` | a password of **letters and digits only** (it goes into `DATABASE_URL` without encoding) |
| `TZ` | the office time zone, for example `Europe/London` |
| `WEB_BIND` | `127.0.0.1` (this laptop only) or `0.0.0.0` (anyone on the network; there is no sign-in) |

The password is set once, when the database volume is first created. Changing it in `.env`
later does not change the database: see "Changing the password later".

Compose refuses to start when `POSTGRES_USER`, `POSTGRES_DB`, `POSTGRES_PASSWORD` or `TZ` is
missing, with a message such as `set POSTGRES_PASSWORD in .env`.

## Deploy

1. Get the commit CI passed:

   ```bash
   git checkout main
   git pull
   ```

   Then name this deploy (used by the backup and the tag below):

   ```bash
   name=deploy-$(date +%Y%m%d-%H%M)
   ```

   Back up the database before every deploy (skip this on the very first deploy, when there is
   no database yet). `backups/` is git-ignored and stays on this laptop:

   ```bash
   mkdir -p backups
   docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "backups/$name.sql"
   ```

   The file must not be empty.

2. Build and start:

   ```bash
   docker compose up -d --build
   ```

3. Wait until `db` and `api` show `healthy` and `web` shows `running`:

   ```bash
   docker compose ps
   ```

4. Smoke check, from the workspace root:

   ```bash
   backend/.venv/bin/python backend/scripts/smoke_check.py
   ```

   Every line must be `PASS` (exit code 0). It checks through `http://localhost:8080`: health is
   `{"status": "ok"}`, the rooms list is JSON, an unknown `/api` path answers JSON with
   `detail`, `/` serves the app, then it creates a test room and two bookings to compare the
   API's clock with the laptop's (a past start is refused; the next quarter hour is booked).
   Use `--base-url` for another address.

5. Time zone: these two must show the same local time:

   ```bash
   docker compose exec api date
   date
   ```

6. Database guard on PostgreSQL (must print `PASS`):

   ```bash
   docker compose exec api python scripts/pg_overlap_check.py
   ```

7. Open `http://localhost:8080` in a browser and check by eye that the page shows
   **"API connected"**.

   Optional, right after the smoke check (its future booking lasts 15 minutes, so only until it
   has ended): press **Change** in the top bar (or open My bookings and answer "Who are you?"),
   enter the name `smoke-check`, open **My bookings** and see that booking listed; it may be
   cancelled there if it has not started yet.

8. Only when steps 3–7 all passed, mark this commit as the good deploy:

   ```bash
   git tag -a "$name" -m "deployed"
   git tag -f deployed
   ```

   `deployed` always points at the last commit that passed these checks, so a failed deploy
   never moves it. The tags stay on this laptop unless a person pushes them.

If any of steps 2–7 fails (a smoke line is not `PASS`, "API connected" is missing,
`pg_overlap_check.py` does not print `PASS`, or `db`/`api` are not healthy within about two
minutes), do not tag: roll back at once (see "Rollback").

### Smoke check leftovers (accepted)

Rooms cannot be deleted in this app. Each smoke-check run leaves behind one room named
`smoke-YYYYMMDD-HHMMSS-<4 letters>` (the name is printed at the start of the run) and the
bookings it made in that room: the future booking is kept; the past-start one is refused, so
normally only one booking stays, and two if the API clock was behind. This is accepted for this
workshop app; the `smoke-` prefix makes them easy to spot.

## Recovery check (after a deploy that changed nginx or Compose)

This proves the "API not reachable" answer and that nginx finds the API again without a
restart of `web`.

1. Stop the API:

   ```bash
   docker compose stop api
   ```

2. Open `http://localhost:8080/api/health`: expect status 503 and
   `{"detail": "API not reachable."}`. The page shows "API not reachable".
3. Start it again and wait until `api` is `healthy`:

   ```bash
   docker compose start api
   docker compose ps
   ```

4. Open `http://localhost:8080/api/health` again: `{"status": "ok"}` within about 30 seconds,
   without restarting `web`.

## Data check

```bash
docker compose restart
```

When everything is healthy again, the rooms made before (including `smoke-` rooms) are still
listed at `http://localhost:8080/api/rooms`. The data lives in the named volume `pgdata`.

## Watching it

- `docker compose ps`: health of each service.
- `docker compose logs -f api`: the API's one line per request and "schema upgraded to
  version N" on start. A `5` in the status column (500, 502, 503) is an error; 404, 409 and 422
  are normal answers. Each service keeps at most 3 log files of 10 MB.
- Health poller: after each deploy, start it in its own terminal from the workspace root and
  leave it running:

  ```bash
  backend/.venv/bin/python backend/scripts/watch_health.py
  ```

  Every minute it asks `/api/health` through nginx and appends one line to
  `monitoring/health.log` (git-ignored). After 3 failures in a row it prints a loud
  `WARNING`, and it says when health is back. If you see the warning, follow the incident
  steps (start with `docker compose ps`). Stop it with Ctrl+C.
- Availability SLO: 99% of checks OK during office hours (Mon–Fri 08:00–18:00) over 30 days:

  ```bash
  backend/.venv/bin/python backend/scripts/watch_health.py --report
  ```

## Rollback

Roll back at once when a deploy check fails; find the cause afterwards. Redeploy the last good
commit, which the `deployed` tag marks:

```bash
git checkout deployed
docker compose up -d --build
```

The volume is kept. Database changes are additive only, so an older build runs on the current
schema (with a warning in the API log). Run the smoke check again and look for "API connected".
Go back with `git checkout main` when a fix is ready to deploy.

If the data itself is wrong (for example after a bad schema step), restore the backup taken just
before the failed deploy (the newest file in `backups/`). This replaces every room and booking
with that backup; bookings made since are lost:

```bash
docker compose down -v
docker compose up -d db
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < backups/<newest file>.sql
docker compose up -d --build
```

If the very first deploy fails there is no `deployed` tag yet: run `docker compose down`, fix the
cause on `main`, wait for green CI and deploy again.

## Backup

Every deploy takes one into `backups/` (step 1). The mob's driver also takes one at the start of
every office day, so at most one office day of bookings can be lost:

```bash
mkdir -p backups
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "backups/daily-$(date +%Y%m%d).sql"
```

Keep at least the newest two files. For an extra one at any other time, by hand:

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > backup.sql
```

Keep `backup.sql` out of git. To restore into an empty database:

```bash
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < backup.sql
```

## Changing the password later

The password in `.env` is only read by PostgreSQL when the volume is first created. To change
it afterwards:

1. Change it inside the database (letters and digits only). Open `psql`:

   ```bash
   docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
   ```

   then type `\password roombooker` (the `POSTGRES_USER` name), enter the new password twice
   (this runs `ALTER USER` for you), and leave with `\q`.

2. Put the same value in `POSTGRES_PASSWORD` in `.env`.
3. Recreate the API so it gets the new `DATABASE_URL`:

   ```bash
   docker compose up -d
   ```

Or start from a fresh volume (this deletes every room and booking; take a backup first):
`docker compose down -v`, then `docker compose up -d --build`.

## Letting others on the network in

Set `WEB_BIND=0.0.0.0` in `.env` and run `docker compose up -d`. Anyone who can reach the
laptop can then use the app; there is no sign-in. Set it back to `127.0.0.1` to close it again.
