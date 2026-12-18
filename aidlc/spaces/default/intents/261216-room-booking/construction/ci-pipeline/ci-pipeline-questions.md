# CI Pipeline Questions

Most of this stage is already settled, so only two questions are open.

What is already known:

- **CI tool:** GitHub Actions. `.github/workflows/ci.yml` came from U5; source: team.md, Deployment.
- **Branch strategy:** trunk-based on `main`, direct push by a person; source: team.md, Way of Working.
- **Gate before work lands:** `make verify`; source: team.md, Testing Posture.
- **Artifact registry:** none. Images are built on the mob laptop at deploy time, and CI only proves they build; source: team.md, Deployment.

The workflow already runs three jobs on every push:

- `make verify`
- the PostgreSQL overlap check on postgres:17.6
- both Docker image builds

Build and Test left 6 targets open. Four of them need the Compose stack running: NFR2.4, NFR5.8, NFR3.4 and AC5.1-deploy. The person's `.env.example` (S5.1) has never been checked by a tool.

## Question 1

Should CI check `.env.example` against `docker-compose.yml`?

The check would run `POSTGRES_PASSWORD=ci-check docker compose --env-file .env.example config -q` in the `images` job. It fails when `.env.example` is missing a variable the Compose file needs. It reads no secret, because the password comes from the command line.

A. Yes, add it to the `images` job (Recommended: it closes S5.1 with a tool, at no cost)
B. No, the person checks it by hand before the first deploy
X. Other (please specify)

[Answer]: A

## Question 2

Should CI start the whole Compose stack and run the smoke check against it?

The new job would run `docker compose up -d --build` with throwaway CI values, then `smoke_check.py` against `http://127.0.0.1:8080`, then a restart to check that data survives. It ends with `docker compose down -v`. This would verify NFR2.4, NFR5.8, NFR3.4 and AC5.1 on every push, and add about 2–3 minutes to CI.

A. Yes, add a `compose-smoke` job (Recommended: the four deploy targets get checked on every push instead of only by hand)
B. No, keep these checks for the by-hand deploy (Deployment Execution)
X. Other (please specify)

[Answer]: B
