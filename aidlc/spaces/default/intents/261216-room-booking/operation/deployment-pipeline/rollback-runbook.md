# Rollback Runbook — Room Booker

**Who:** the person who ran the deploy, at the mob laptop. There is no on-call rota for this workshop app: if this runbook doesn't bring the app back, tell the mob and stop. Don't improvise.

**When:** at once, when any rollback trigger in `deployment-strategy.md` fires. Don't try a fix forward first (Q2 = A).

## 1. Go back to the last good build

The `deployed` tag still points at the last commit that passed the smoke check, because a failed deploy never moves it.

```bash
git checkout deployed
docker compose up -d --build
docker compose ps        # db healthy, api healthy, web running
backend/.venv/bin/python backend/scripts/smoke_check.py   # every line PASS
```

Then open `http://localhost:8080` and check that it shows "API connected".

- The data in `pgdata` is kept. Schema changes are additive only, so the older build runs on the current schema, with "schema is newer" as a warning in `docker compose logs api`.
- Return to `main` with `git checkout main` only when the next fix is ready to deploy.

## 2. If step 1 fails too: restore the data

Do this only when the data itself is wrong, for example after a bad schema step. **This replaces every room and booking with the backup taken just before the failed deploy.** Bookings made since that backup are lost.

1. Find the backup taken before the failed deploy: `ls -t backups/`. It is the newest file.
2. Start from an empty database:

   ```bash
   docker compose down -v                    # deletes the pgdata volume
   docker compose up -d db                   # wait until db is healthy
   docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < backups/<that file>.sql
   docker compose up -d --build              # still on the 'deployed' checkout
   ```

3. Run the smoke check again, and look for "API connected".

## 3. If there is no `deployed` tag yet (the first deploy failed)

There is nothing to roll back to. Run `docker compose down` and leave the app off. The volume is kept unless you add `-v`. Fix the cause on `main`, wait for CI to go green, and deploy again.

## 4. Afterwards

- Write down in the team's notes what failed, which smoke line it was, and the `docker compose logs api` lines around it.
- Fix it on `main` with a test first. Push, wait for CI to go green, then deploy again following `cd-config.md`.
- Leave the failed commit untagged. Only a deploy that passes is tagged.

## Tested?

Not yet. The first rollback drill is part of Deployment Execution: deploy, then roll back to `deployed` on purpose, then run the smoke check.

## Sources

- `deployment-strategy.md`, `cd-config.md` (this folder)
- `docs/deploy.md` (Rollback, Backup)
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`, `construction/u5-packaging/infrastructure-design/cicd-pipeline.md`
- `construction/ci-pipeline/quality-gates.md` (G8)
- team.md: Deployment ("Database changes are kept additive")
