# Deployment Execution Questions

## Pre-deployment checks (done 2026-12-18)

- **Target:** Docker Compose on the mob laptop, as `operation/deployment-pipeline/cd-config.md` describes. The deploy does not use AWS, so no AWS identity check applies. Environment Provisioning was skipped because there is no cloud environment.
- **Port 8080:** free. The other Compose stacks on this laptop use different ports.
- **Build and tests:** `make verify` passes (233 pytest, 81 vitest). The PostgreSQL checks passed on a throwaway PostgreSQL (`construction/build-and-test/test-results.md`).
- **Database migrations:** none to run by hand. The API upgrades the schema itself at start-up, and the changes are additive only. This first deploy creates the schema on an empty volume.
- **Not ready:** everything since the initial commit is still uncommitted. `main` has only `045f653 Initial commit`, so CI has never run on this code. Team.md says to deploy only after the work lands on `main` and CI is green, and only a person pushes.
- **`.env`:** it doesn't exist yet. You create it from `.env.example` and choose the password. AI-DLC may not read either file.
- **Still to do from Deployment Pipeline:** add the backup and tag steps to `docs/deploy.md`, and add `backups/` to `.gitignore`.

## Question 1

How should this first deploy happen?

A. I make the `docs/deploy.md` and `.gitignore` changes now, and commit everything as one commit on `main` if you ask me to. You push and wait for CI to go green, create `.env`, and run the steps in `cd-config.md` yourself. You paste the output here, and I write the deployment log and the smoke and health reports from it. This matches team.md: a person deploys by hand (Recommended)
B. Same preparation, and you push and wait for green. Then you let me run the deploy commands here, showing each one before I run it. You create `.env` first, and I never open it.
C. No deploy now. Record that nothing was deployed, and keep the deploy checks (NFR2.4, NFR5.8, NFR3.4, AC5.1, S5.1) open for the next time.
X. Other (please specify)

[Answer]: B. Their words: "Option 2. First commit all the work so far to main: one commit per unit if the history allows, otherwise one commit with a clear message. I'll push and wait for green CI, then you run each deploy command here, showing it first. I create .env myself and you never open it."

## Preparation done (2026-12-18)

- `docs/deploy.md` gained the deploy name, the backup before every deploy, the `deploy-*` and `deployed` tags, and rollback to `deployed` with a backup restore. `.gitignore` gained `backups/`.
- `make verify` passed (233 pytest, 81 vitest).
- Commit `d1119de` on `main` holds all the work, the AI-DLC records and `.env.example`. It is one commit because the units share files. It does not include `.env`, `backups/` or `backend/roombooker.egg-info/`. Nothing was pushed.

## Consolidated Summary Confirmation

- A person pushes `main` and waits until all three CI jobs pass, including the new `.env.example` check. Nothing is deployed before CI is green.
- The person creates `.env` from `.env.example`. AI-DLC never opens either file.
- AI-DLC then runs each deploy step from `docs/deploy.md` and `cd-config.md` in this chat, and shows every command before running it. The steps are: name, then `up -d --build` (no backup, because this is the first deploy), `ps`, smoke check, time zone, database guard, then the person looks for "API connected", then the tags.
- If any check fails, AI-DLC rolls back at once. This is the first deploy, so there is no `deployed` tag: the rollback runs `docker compose down` and keeps the volume.
- AI-DLC writes `deployment-log.md`, `smoke-test-results.md` and `health-check-report.md` from the real output.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
