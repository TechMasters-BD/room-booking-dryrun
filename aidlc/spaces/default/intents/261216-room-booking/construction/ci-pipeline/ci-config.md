# CI Configuration — Room Booker

**Tool:** GitHub Actions. **File:** `.github/workflows/ci.yml`.
**Triggers:** `push` on any branch, plus `workflow_dispatch`.
**Permissions:** `contents: read`. No repository secrets. CI never pushes, publishes or deploys anything.

U5 wrote the workflow and this stage reviewed it. The stage made one change: a `.env.example` check in the `images` job (question Q1 = A).

## Branch strategy

The team works trunk-based on `main`, with no long-lived branches. Each piece of work is one squash commit made locally on `main`, and a person pushes `main`; the AI never pushes (team.md, Way of Working). CI runs on every push. Nothing is merged by CI, so the gate is a red or green run on the commit before a person deploys it.

## Jobs

The three jobs run in parallel, and a run is green only when all three pass.

| Job | Runner | Steps | What it proves |
|---|---|---|---|
| `verify` (make verify) | ubuntu-latest, Python 3.12, Node 24 with npm cache | checkout, setup-python, setup-node, `make setup`, `make verify` | `ruff check`; the backend pytest suite (SQLite, including the database-level overlap rule); the frontend vitest suite; `vite build`. This is the same command Build and Test ran (233 pytest, 81 vitest) |
| `postgres` (PostgreSQL overlap check) | ubuntu-latest with a postgres:17.6 service container (health-checked with `pg_isready`) | checkout, setup-python, `pip install './backend[postgres]'`, `python backend/scripts/pg_overlap_check.py` with `DATABASE_URL` pointing at the service | On PostgreSQL itself: the schema, the `EXCLUDE USING gist` no-overlap constraint, the `end_at > start_at` check, the U3 cancel rules, and the U4 day-view clipping and finder checks. This is the script Build and Test ran against a throwaway PostgreSQL (PASS) |
| `images` (Docker images) | ubuntu-latest | checkout, **Check .env.example against docker-compose.yml** (new), `docker build` backend, `docker build` frontend | `.env.example` gives every variable the Compose file requires, and both deploy images build |

### New step: `.env.example` check (Q1 = A)

```yaml
- name: Check .env.example against docker-compose.yml
  run: docker compose --env-file .env.example config -q
  env:
    POSTGRES_PASSWORD: ci-check-only
```

- Every variable in `docker-compose.yml` is written `${VAR:?...}`, so `config -q` fails with that variable's message when `.env.example` leaves one out. `WEB_BIND` is the one exception: it has a default.
- `.env.example` leaves the password empty on purpose. A variable set in the step's environment takes precedence over the env file, so the throwaway value `ci-check-only` satisfies `POSTGRES_PASSWORD`. No real secret is involved.
- If `.env.example` is missing from the commit, the step fails because the env file cannot be found.
- The step reads the file only inside CI. AI-DLC does not read it on this laptop, where the permission rules deny `./.env.*`. Its first real result will come from the first push that includes it. `git check-ignore` confirms that `.env.example` is not ignored, so it will be committed.

### Not added: full Compose stack smoke (Q2 = B)

The person chose to keep NFR2.4, NFR5.8, NFR3.4 and AC5.1-deploy for the deploy done by hand. Deployment Execution runs `smoke_check.py` against nginx on port 8080 after `docker compose up`. CI does not start the Compose stack.

## Artifacts

There is no registry. CI tags the images `roombooker-api:ci` and `roombooker-web:ci` and then discards them. At deploy time, `docker compose up --build` on the mob laptop builds the deployed images from the checked-out `main` commit (team.md, Deployment). To roll back, redeploy the previous `main` commit.

## Caching and speed

npm is cached by `frontend/package-lock.json` and pip is not cached. All three jobs run in parallel. Locally, `make verify` takes well under 2 minutes, so the CI time is mostly runner start-up and installs.

## Sources

- `.github/workflows/ci.yml` (U5 code generation, edited in this stage)
- `docker-compose.yml`, `Makefile`
- `construction/u5-packaging/code-generation/code-summary.md`: the CI decision D11, and the `.env.example` the person created by hand
- `construction/build-and-test/build-and-test-summary.md`: NFR4.3 and TC-CI hand-offs to this stage; S5.1 Unverified
- `construction/build-and-test/test-results.md`: the `make verify` counts and the PostgreSQL run
- `construction/ci-pipeline/ci-pipeline-questions.md`: Q1 = A, Q2 = B
- team.md: Way of Working, Testing Posture, Deployment
