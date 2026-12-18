# Deployment Pipeline Questions

Most of the deploy is already decided:

- **Environment:** one deploy target, Docker Compose on the mob laptop. There is no staging and no production tier, so nothing gets promoted between environments.
- **Who deploys:** a person, by hand, after work lands on `main` and CI is green. Nothing deploys automatically.
- **Strategy:** recreate. `docker compose up -d --build` replaces the containers. One laptop has no room for blue/green or canary.
- **Smoke check:** health through nginx on port 8080, plus "API connected" on the page.
- **Rollback:** redeploy the previous `main` commit. Schema changes are additive only.
- **Feature flags:** none. Every unit is complete when it lands.

Sources: team.md (Deployment, Way of Working); `docs/deploy.md`; the U5 infrastructure design; `construction/ci-pipeline/ci-config.md`; `construction/ci-pipeline/quality-gates.md`.

Three things are still open.

## Question 1

How should we record which commit is deployed, so a rollback knows what "the previous one" is?

A. A local git tag on every deploy (`deploy-YYYYMMDD-HHMM`) plus a moving `deployed` tag. Rollback checks out the tag before the current one. No code change is needed, and the tags stay local unless a person pushes them (Recommended)
B. Stamp the commit into the images as a label (a build argument in both Dockerfiles), read back with `docker inspect`
C. Nothing. Find it in `git log` when needed
X. Other (please specify)

[Answer]: A

## Question 2

When does a deploy get rolled back?

A. When any smoke-check line FAILs, or "API connected" is missing, roll back at once to the last good tag, then look into the cause on the old build (Recommended)
B. Try one quick fix forward first, and roll back only if that fails too
X. Other (please specify)

[Answer]: A

## Question 3

Should we back up the database before each deploy?

A. Yes. Run `pg_dump` into `backups/<tag>.sql` before every `docker compose up`, with `backups/` git-ignored. It's cheap, and it covers a bad schema step (Recommended)
B. Only before a deploy whose commit changes the schema
C. No, keep the backup a by-hand choice as `docs/deploy.md` says now
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- The deploy target is the one Docker Compose deploy on the mob laptop, done by a person after CI is green. There is no promotion between environments and no feature flags.
- The strategy is recreate (`docker compose up -d --build`), and the smoke check runs after every deploy.
- Q1 = A: each deploy gets a local tag `deploy-YYYYMMDD-HHMM`, and the moving tag `deployed` points at the current one. Rollback uses the deploy tag before it. Tags stay local unless a person pushes them.
- Q2 = A: if any smoke line FAILs or "API connected" is missing, roll back at once to the last good tag, then look into the cause.
- Q3 = A: run `pg_dump` into `backups/<tag>.sql` before every `docker compose up`. `backups/` is git-ignored.
- Files to write: `cd-config.md`, `deployment-strategy.md` and `rollback-runbook.md`. The person deploys by hand, so `docs/deploy.md` needs the tag and backup steps. That is a later code change (Deployment Execution), because this stage only designs.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
