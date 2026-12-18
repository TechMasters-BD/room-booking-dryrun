# Test Results — Room Booker

Run on 2026-12-18 on the development machine (WSL2 Linux; local venv Python 3.14.4, Node from `frontend/node_modules`). Commands were run from the repository root, or from `backend/` and `frontend/` as each unit's instructions say.

## Build

| Command | Result |
|---|---|
| `make verify` | **Exit 0.** ruff "All checks passed!"; pytest **233 passed**, 1 warning (Starlette's httpx deprecation, present since U1); Vitest **13 files, 81 tests passed**; `vite build` ✓ (31 modules; `index.js` 162.39 kB, 51.05 kB gzip). |

`make verify` also ran at the U4 checkpoint at 15:00:36–15:00:48Z with the same counts, exit 0, about 12 seconds end to end.

## Unit test commands (each distinct command run once)

| Unit | Command | Result |
|---|---|---|
| U1 | `pytest tests/test_db.py tests/test_rooms.py tests/test_api.py` | 47 passed, exit 0 |
| U1 | `vitest run src/api.test.js src/components/ApiBadge.test.jsx src/pages/RoomsPage.test.jsx` | 3 files, 27 passed, exit 0 |
| U2 | `pytest tests/test_bookings.py tests/test_booking_db.py tests/test_booking_api.py tests/test_db.py::test_migrate_runs_on_a_newer_stored_version_with_a_warning` | 60 passed, exit 0 |
| U2 | `vitest run src/name.test.js src/api.test.js src/components/NameGate.test.jsx src/pages/BookPage.test.jsx` | 4 files, 32 passed, exit 0 |
| U3 | `pytest tests/test_my_bookings.py tests/test_my_bookings_db.py tests/test_my_bookings_api.py tests/test_booking_api.py` | 59 passed, exit 0 |
| U3 | `vitest run src/api.test.js src/pages/MyBookingsPage.test.jsx src/components/BookingRow.test.jsx` | 3 files, 33 passed, exit 0 |
| U4 | `pytest tests/test_availability.py tests/test_availability_db.py tests/test_availability_api.py` | 73 passed, exit 0 |
| U4 | `vitest run src/api.test.js src/times.test.js src/pages/DayPage.test.jsx src/pages/FindPage.test.jsx src/components/DaySlots.test.jsx src/components/RoomFinder.test.jsx` | 6 files, 40 passed, exit 0 |
| U5 | `pytest tests/test_smoke_check.py` | 12 passed, exit 0 |

Some unit commands share files (for example `api.test.js` and `test_booking_api.py`), so their counts overlap. The project totals are the `make verify` numbers: 233 backend and 81 frontend tests. Nothing failed and nothing was skipped.

## Other checks run in this stage

| Check | Result |
|---|---|
| API start with `DATABASE_URL='mysql://nowhere/x'` (NFR5.4) | Stopped at start, exit 3, one line `ERROR Database start failed: DatabaseConfigError: DATABASE_URL must be a postgresql:// URL or unset.`; the URL value is not logged. |
| API start with `ROOMBOOKER_DB_PATH=/nonexistent-dir/x.db` (NFR5.4) | Stopped at start, exit 3, one line `ERROR Database start failed: OperationalError: unable to open database file`. |
| `scripts/pg_overlap_check.py` with no PostgreSQL URL | Refuses as designed: `FAIL: set DATABASE_URL to a postgresql:// URL; this check is for PostgreSQL only.` There is no PostgreSQL server here, and the team does not use Docker for local work, so the PostgreSQL checks were not run. |
| `git check-ignore` | `backend/roombooker.db` (by `*.db`) and `.env` are ignored. |
| Source review by search | No `dangerouslySetInnerHTML`/`innerHTML` in `frontend/src`. No CORS middleware. No string-built SQL (`execute(f…`, `%`, `.format`) in `backend/roombooker`. No secret values in source, Compose or CI, apart from the CI-only test password `ci-only-password` (S5.6). |
| Deploy files review | Only `web` publishes a port (`${WEB_BIND:-127.0.0.1}:8080`). The API image runs as `USER app`; nginx uses `nginxinc/nginx-unprivileged:1.29-alpine`. Base images are pinned (`python:3.12-slim`, `node:24-slim`, `postgres:17.6`). Installs use `npm ci` and exact `==` pins. `TZ` and the PostgreSQL variables are required (`:?`). |
| `.env.example` | **Missing.** It is U5's deliverable. Writing it was blocked by a permission rule on this machine (no `.env.*` files), so it was never created. |
| Cross-unit traceability (`aidlc engine sensor-traceability --stage build-and-test`) | pass: true, nothing uncovered (see `cross-unit-traceability.md`). |

## Coverage

There is no coverage floor: the team set no coverage minimum, and the workshop scope adds none. No coverage command was run.

## Where frontend behaviour was checked

Every frontend test ran in **Vitest with jsdom**, a DOM emulator in Node. No real browser engine ran any check in this stage, so these are integration results, not browser or end-to-end results.

## Target verdicts

The full Target Verification Matrix is in `build-and-test-summary.md`. Counts:

| Verdict | Targets |
|---|---|
| Met | 89 |
| Not Met | 1 (S5.1: `.env.example` missing) |
| Unverified, need PostgreSQL or the deploy | 13 |
| Unverified, need a real browser | 5 |
| N/A | 3 |

## Failure handling

The failure rule applies: one target is Not Met, and 13 are Unverified because they need PostgreSQL or the Compose deploy.

1. **In-stage fix.** S5.1 needs `.env.example` written. The permission rule on this machine blocks that, and it is not worked around. The PostgreSQL and deploy checks need a PostgreSQL server or a deploy. Neither exists here, and running either through Docker would break the team's "no Docker for local work" rule and the rule that a person deploys.
2. **Classify.** S5.1 is a missing U5 Code Generation output. The fix is one five-line file: effort about 5 minutes, no cost, low risk. It needs the person either to create the file or to allow writing it. The PostgreSQL targets have no code-side fix: CI's `postgres` job (CI Pipeline, next stage) and the first deploy (Deployment Execution) are their first real runs.
3. **Loop-back.** None was taken. Going back to Code Generation alone would hit the same blocked write, so this is put to the person.
4. **Halt-and-ask.** The decision is asked at this stage, with the candidate fix and its impact.

## Re-run after loop-back 1 (2026-12-18, about 15:35Z)

- U5 Code Generation was reopened. The person created `.env.example` by hand because AI-DLC's file tools are denied `./.env.*`. U5 was reviewed again (READY, 4 Minor) and its checkpoint `make verify` passed (15:31:41–15:31:56Z).
- All nine unit commands ran again with the same results: 47, 60, 59, 73 and 12 pytest; 27, 32, 33 and 40 Vitest. Every one exited 0.
- `make verify`: exit 0 (233 + 81 tests, ruff clean, build OK).
- S5.1 moves from Not Met to Unverified. The file now exists, but AI-DLC cannot read its contents. The person checks it with `docker compose --env-file .env.example config` before the first deploy.
- Counts now: 89 Met, 0 Not Met, 19 Unverified (13 PostgreSQL or deploy, 1 `.env.example` contents, 5 real browser), 3 N/A.
- The failure rule still applies, because 14 targets that are not browser targets are Unverified. None has a fix on the code side. They need PostgreSQL (CI's `postgres` job, the next stage), the deploy (a person, Deployment Execution), or the person's own look at `.env.example`. This is put to the person.

## PostgreSQL run (the person's request, 2026-12-18, about 15:45Z)

The person asked for this run: "Start PostgreSQL in Docker (with the project's Compose file if it has one, otherwise docker run postgres:16 on port 5432), run the PostgreSQL checks against it with TEST_DATABASE_URL, then stop the container. Show me each docker command before you run it. The .env.example check stays open: I created that file myself."

How it was done (each docker command was shown before it ran):

- The project's Compose file was used, under a separate project name so that the deploy's `pgdata` volume was never touched.
- Port 5432 was already taken on this laptop, so the database was published on 127.0.0.1:55432.
- The check script reads `DATABASE_URL`, not `TEST_DATABASE_URL`, so `DATABASE_URL` was set for that one command, as CI does.
- The password was the throwaway value `pgcheck-only`.

| Step | Command | Result |
|---|---|---|
| Driver | `backend/.venv/bin/python -m pip install -e './backend[postgres]'` | psycopg 3.3.10, the project's own pin |
| Docker 1 | `POSTGRES_USER=postgres POSTGRES_PASSWORD=pgcheck-only POSTGRES_DB=postgres TZ=Europe/London docker compose -p roombooker-pgcheck run -d --name roombooker-pgcheck-db --publish 127.0.0.1:55432:5432 db` | postgres:17.6 pulled and started |
| Docker 2 | `docker exec roombooker-pgcheck-db pg_isready -U postgres -h 127.0.0.1` | accepting connections on the first try |
| Checks | `DATABASE_URL=postgresql://postgres:pgcheck-only@127.0.0.1:55432/postgres .venv/bin/python scripts/pg_overlap_check.py` | **PASS** (exit 0): the direct overlapping insert was refused; 20 concurrency rounds left one booking each; 20 double-cancel rounds cancelled once each; list times are `YYYY-MM-DDTHH:MM:SS`; the day view clips a booking from the day before to 00:00; the finder lists a room whose booking only touches the search |
| Docker 3 | `docker exec roombooker-pgcheck-db psql -U postgres -At -c "SELECT … FROM information_schema.columns / pg_constraint …"` | `start_at` and `end_at` are `timestamp without time zone`; `bookings_check CHECK ((end_at > start_at))`; `bookings_no_overlap EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)`; foreign key to `rooms`; 0 rooms left after the script cleaned up |
| Docker 4 | `docker rm -f roombooker-pgcheck-db` | removed |
| Docker 5 | `docker compose -p roombooker-pgcheck down -v` | the throwaway volume `roombooker-pgcheck_pgdata` and network removed; no `roombooker` volume left |

Counts now: 97 Met, 0 Not Met, 11 Unverified, 3 N/A. Of the Unverified targets:

- 4 need the Compose deploy: NFR2.4, NFR5.8, NFR3.4, AC5.1-deploy.
- 1 is a failing step-2 upgrade on PostgreSQL (NFR5.7-PG).
- 1 is the contents of `.env.example` (S5.1, left open as the person said).
- 5 need a real browser.

## Accepted failure (the person's choice, 2026-12-18)

The person chose "Accept failure" for the six targets still open. They are recorded here as open, not as Met:

- **NFR2.4, NFR5.8, NFR3.4, AC5.1-deploy:** need the Compose deploy. Deployment Execution owns them, and a person deploys.
- **NFR5.7-PG:** step 2 failing on a PostgreSQL database whose rows already overlap. No later stage owns it.
- **S5.1:** the contents of `.env.example`, which the person created and keeps open.

The five browser targets (P1.2, S2.6, S2.7, NFR1.13, S4.4) were checked in jsdom only.

## Loop-Back Log

### Loop-back 1 — 2026-12-18T15:22:00Z

- **Diagnosis:** S5.1 is Not Met. `.env.example`, a U5 Code Generation deliverable in its approved plan, was never written, because this machine's permission rule blocks writing `.env.*` files. Every build and test command passed.
- **Root-cause stage:** Code Generation, unit `u5-packaging`.
- **Planned fix:** add `.env.example` at the repository root, listing the variable names with no secret values: `POSTGRES_USER=roombooker`, `POSTGRES_PASSWORD=` (empty), `POSTGRES_DB=roombooker`, `TZ=Europe/London`, `WEB_BIND=127.0.0.1`, with short comments. Then tick U5's remaining plan boxes and re-run Build and Test. The person allows that one write, or creates the file.
- **Estimated impact:** about 5 minutes of effort, no financial cost, low risk (one new file, no code change).
- **Chosen by:** the person ("Retry with fix").
