# Security Requirements — U5 `u5-packaging`

Sources: `requirements.md` (NFR1–NFR5, accepted limitation: no sign-in, trusted `X-User`), `contract-summary.md` (C1: the API is not public; its only outside consumer is the deploy smoke check), `unit-of-work.md` (U5), team Deployment practice (`team.md`), project rules (`project.md`: no Docker for local development), construction guardrail (no hard-coded secrets), U2 hand-off (`TZ`, `btree_gist`, PostgreSQL check), answers in `nfr-requirements-questions.md` (Q1 = A, Q2 = A). U5 has no `functional-spec.md` of its own (packaging unit, no business behaviour); the behaviour it packages is in U1's and U2's `functional-spec.md`.

| ID | Requirement | Pass check |
|---|---|---|
| NFR2.4 | Through nginx, every API error keeps the `{"detail": ...}` body; nginx adds no HTML error page for `/api` answers from the API | smoke check: `GET /api/rooms/999/nothing` through port 8080 answers JSON |
| NFR5.8 | PostgreSQL data lives in a named Compose volume, so rooms and bookings survive `docker compose down` and `up` (not `down -v`) | by hand at the first deploy: create a room, restart, it is still there |
| NFR1.8 | The PostgreSQL overlap guard (U2 step 2) and the 20-round concurrency check run against a real PostgreSQL in CI on every push (`backend/scripts/pg_overlap_check.py` against a throwaway service database), and once by hand after each deploy | CI job green; by-hand PASS recorded in the deploy notes |
| NFR3.4 | The API container runs with the laptop's time zone (`TZ`), so "a booking cannot start in the past" uses office time | smoke check prints the container's `date` next to the laptop's |
| NFR4.3 | CI runs `make verify` and builds both images on every push; a red CI blocks the deploy (team practice) | GitHub Actions run |
| S5.1 | No secret in any committed file: the PostgreSQL password comes from a git-ignored `.env` beside `docker-compose.yml`; the repo has `.env.example` with the variable names and no values; Compose refuses to start if the password is empty (`${POSTGRES_PASSWORD:?...}`) | `git grep` for the password finds nothing; `docker compose config` without `.env` fails with the message |
| S5.2 | Only nginx publishes a port (8080). PostgreSQL and the API are reachable only on the Compose network | `docker compose ps` shows one published port |
| S5.3 | The API container runs as a non-root user; nginx uses the official unprivileged image or drops to its worker user | `docker compose exec api id` is not root |
| S5.4 | Images use pinned base image tags (no `latest`) and install exact pins from `pyproject.toml` (with the `postgres` extra) and `package-lock.json` (`npm ci`) | Dockerfile review |
| S5.5 | The API's database user may create the `btree_gist` extension (the Compose `POSTGRES_USER`, superuser in the official image) | first start logs "schema upgraded to version 2" |
| S5.6 | CI uses no repository secrets: the throwaway PostgreSQL password is a fixed test value inside the CI file, scoped to that job only, never reused for the deploy | workflow review |
| S5.7 | Docker is used only for the deploy and CI images; local development stays `make backend` / `make frontend` (project rule) | Makefile unchanged for development |

Accepted limitation (unchanged): anyone who can reach port 8080 can claim any name in `X-User`.
