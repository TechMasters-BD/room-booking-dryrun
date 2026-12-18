# Build and Test Summary — Room Booker

Sources: the code generation plans (with their Testing Contracts), unit test instructions and code summaries of U1–U5; every file under each unit's `nfr-requirements/` and `nfr-design/`; `aidlc-state.md` (Test Strategy Minimal, scope workshop, CI Pipeline and Deployment Execution still ahead); team practices in `team.md`. Results come from `test-results.md`.

## Overall status

- **Build:** passes. `make verify` exits 0: ruff clean, 233 backend tests, 81 frontend tests, frontend build.
- **Unit tests:** every unit's command passes; nothing failed or was skipped.
- **Stage result:** **not yet successful.** After loop-back 1 and a PostgreSQL run that the person asked for, no target is Not Met and every PostgreSQL check passes. Six targets are still Unverified:
  - four need the Compose deploy;
  - one needs a failing step-2 upgrade on PostgreSQL;
  - one is the contents of the person's `.env.example`, which AI-DLC cannot read.

  Five frontend targets were checked only in jsdom, not in a real browser.

## Test types

| Type | Generated | Where it runs |
|---|---|---|
| Backend unit and API tests (pytest + httpx, real SQLite files) | yes, per unit | Python; in `make verify` |
| Frontend component and page tests (Vitest + Testing Library) | yes, per unit | jsdom (DOM emulator), not a real browser |
| PostgreSQL checks (`backend/scripts/pg_overlap_check.py`) | yes (U2, U3, U4 add rounds) | passed here on postgres:17.6 (Compose `db`, run once); CI's `postgres` job; by hand after a deploy |
| Deploy smoke check (`backend/scripts/smoke_check.py`) | yes (U5) | by hand after a deploy |
| Integration, performance, security instruction files | no | The Minimal test strategy generates none. Hand timings were taken per unit in Code Generation. |

## Coverage expectations

There is no coverage floor for the project or any unit. The team set "no coverage minimum for this workshop app", and the workshop scope adds no floor. The Minimal strategy asks for one test per requirement and a happy-path test per component; each unit's traceability maps its acceptance criteria and rules to tests.

## Target Verification Matrix

Verdicts: Met, Not Met, Unverified, N/A. "PG" means the target's PostgreSQL half; the SQLite half has its own row.

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| P1.1 | u1 performance-requirements | health, list, create p95 < 200 ms, 500 rooms | worst 2.7 / 9.2 / 26.8 ms at 510 rooms | u1 code-summary (hand timing) | code-generation | Met |
| P1.2 | u1 performance-requirements | Rooms page shows data within 1 s of load | not measured in a real browser | RoomsPage tests ran in jsdom only | — | Unverified |
| P1.3 | u1 performance-requirements | `make verify` short enough for every commit | about 12 s | checkpoint run 15:00:36–15:00:48Z | build-and-test | Met |
| SC1.1 | u1 scalability-requirements | up to 500 rooms, no paging | timed at 510 rooms | u1 code-summary | code-generation | Met |
| SC1.2 | u1 scalability-requirements | one API process | one `api` service in Compose | `docker-compose.yml` | build-and-test | Met |
| NFR5.1 | u1 reliability-requirements | rooms survive restart | test passes | `test_db.py` in `make verify` | build-and-test | Met |
| NFR5.2 | u1 reliability-requirements | tables created, never dropped; start twice | test passes | `test_db.py` | build-and-test | Met |
| NFR5.3 | u1 reliability-requirements | unknown room id refused | test passes | `test_db.py` | build-and-test | Met |
| NFR5.4 | u1 reliability-requirements | fail fast at start, one clear line; 500 JSON in a request | exit 3 with one `Database start failed` line (bad URL, bad path); request test passes | test-results "Other checks"; `test_api.py` | build-and-test | Met |
| NFR3.1 | u1 reliability-requirements | fixed-width time text; end ≤ start refused (SQLite) | test passes | `test_db.py` | build-and-test | Met |
| NFR3.1-PG | u1 reliability-requirements | timestamp column and end check on PostgreSQL | `timestamp without time zone`; `CHECK ((end_at > start_at))` | postgres:17.6 via Compose `db`, `pg_constraint` query (test-results "PostgreSQL run") | build-and-test | Met |
| NFR4.1 | u1 reliability-requirements | `make verify` passes | exit 0 | test-results "Build" | build-and-test | Met |
| NFR2.1 | u1 reliability | every error `{"detail"}` (422, 404, 405, 500) | tests pass | `test_api.py` | build-and-test | Met |
| NFR2.2 | u1 reliability | 500 shows no cause | test passes | `test_api.py` | build-and-test | Met |
| S1.1 | u1 security-requirements | name 1–100 chars | tests pass | `test_rooms.py` | build-and-test | Met |
| S1.2 | u1 security-requirements | capacity integer 1–1000 | tests pass | `test_rooms.py` | build-and-test | Met |
| S1.3 | u1 security-requirements | bound parameters only | no string-built SQL found | source search | build-and-test | Met |
| S1.4 | u1 security-requirements | no secrets; `.db` and `.env` ignored | both ignored; no secrets | `git check-ignore`; source search | build-and-test | Met |
| S1.5 | u1 security-requirements | text only, no raw HTML | no `innerHTML` use | source search | build-and-test | Met |
| S1.6 | u1 security-requirements | no bodies, names or URL in logs | log tests pass | `test_api.py` and others | build-and-test | Met |
| S1.7 | u1 security-requirements | no CORS opening | no CORS middleware | source search | build-and-test | Met |
| O1.1 | u1 observability | one log line per request | test passes | `test_api.py` | build-and-test | Met |
| O1.2 | u1 observability | 500 logged with traceback, not sent | test passes | `test_api.py` | build-and-test | Met |
| O1.3 | u1 observability | bodies, `X-User`, URL never logged | tests pass | log tests | build-and-test | Met |
| O1.4 | u1 observability | health route and "API connected" badge | API and badge tests pass (badge in jsdom) | `test_api.py`, `ApiBadge.test.jsx` | build-and-test | Met |
| NFR1.1 | u2 performance | booking p95 < 200 ms at 50 rooms, 5,000 bookings | p95 13.8 ms | u2 code-summary | code-generation | Met |
| NFR1.2 | u2 performance | guard uses an index (SQLite) | test passes | `test_booking_db.py` | build-and-test | Met |
| NFR1.2-PG | u2 performance | exclusion constraint on PostgreSQL | `bookings_no_overlap EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)` | `pg_constraint` query (test-results "PostgreSQL run") | build-and-test | Met |
| NFR1.3 | u2 performance | 20 rounds finish < 10 s | passes inside `make verify` | `test_booking_db.py` | build-and-test | Met |
| NFR1.4 | u2 performance | concurrent overlap: one booking, rest 409 (SQLite) | test passes | `test_booking_db.py` | build-and-test | Met |
| NFR1.4-PG | u2 performance | same on PostgreSQL | 20 rounds left one booking each | `pg_overlap_check.py` PASS on postgres:17.6 | build-and-test | Met |
| NFR1.5 | u2 performance | other rooms or touching slots not blocked | test passes | `test_booking_db.py` | build-and-test | Met |
| NFR1.6 | u2 reliability | direct overlapping insert or update refused (SQLite) | tests pass | `test_booking_db.py` | build-and-test | Met |
| NFR1.6-PG | u2 reliability | same on PostgreSQL | direct overlapping insert refused | `pg_overlap_check.py` PASS on postgres:17.6 | build-and-test | Met |
| NFR1.7 | u2 reliability | no "database is locked" | test passes | `test_booking_db.py` | build-and-test | Met |
| NFR5.5 | u2 scalability | 50 rooms and 5,000 bookings | all timings taken at that size | u2, u3, u4 code-summaries | code-generation | Met |
| NFR5.6 | u2 reliability | schema step 2 upgrades v1; older build runs | tests pass | `test_db.py` | build-and-test | Met |
| NFR5.7 | u2 reliability | step 2 failure stops the API, version stays 1 (SQLite) | test passes | `test_db.py` | build-and-test | Met |
| NFR5.7-PG | u2 reliability | same on PostgreSQL | not run: the check script starts from an empty database, so step 2 cannot fail there | needs a version-1 PostgreSQL database with overlapping rows | none scheduled | Unverified |
| NFR3.2 | u2 reliability | "now" is local time; `TZ` passed in the deploy | fixed-clock tests pass; `TZ` is required in Compose | tests; `docker-compose.yml` | build-and-test | Met |
| NFR3.3 | u2 reliability | `10:00` and `10:00:00` store the same | test passes | `test_booking_db.py` | build-and-test | Met |
| NFR4.2 | u2 reliability | `make verify` passes | exit 0 | test-results | build-and-test | Met |
| NFR2.3 | u2 reliability | every U2 error JSON with its status | tests pass | `test_booking_api.py` | build-and-test | Met |
| S2.1 | u2 security | `X-User` 1–100 chars after trim | tests pass | `test_booking_api.py` | build-and-test | Met |
| S2.2 | u2 security | stored name is the trimmed header | test passes | `test_booking_db.py` | build-and-test | Met |
| S2.3 | u2 security | body checked before any database call | tests pass | `test_bookings.py` | build-and-test | Met |
| S2.4 | u2 security | bound parameters | no string-built SQL | source search | build-and-test | Met |
| S2.5 | u2 security | 409 and 500 leak nothing | test asserts exact text | `test_booking_api.py` | build-and-test | Met |
| S2.6 | u2 security | page shows `detail` or "API not reachable", never a status | passes in jsdom only | `BookPage.test.jsx` | — | Unverified |
| S2.7 | u2 security | name kept in `sessionStorage` only | passes in jsdom only | `name.test.js` | — | Unverified |
| O2.1 | u2 observability | booking uses the one request line | test passes | `test_booking_api.py` | build-and-test | Met |
| O2.2 | u2 observability | no name, body or other bookings in the log | test passes | log test | build-and-test | Met |
| O2.3 | u2 observability | schema step 2 logs once, failure logs clearly (SQLite) | test passes | `test_db.py` | build-and-test | Met |
| O2.4 | u2 observability | 409 not logged as an error; other DB errors once | test passes | `test_booking_api.py` | build-and-test | Met |
| NFR1.9 | u3 performance | list and cancel p95 < 200 ms | 9.7 ms / 13.2 ms | u3 code-summary | code-generation | Met |
| NFR1.10 | u3 performance | `bookings_user_end` index | left out by the person's choice | u3 code-generation question Q1 = A; p95 9.7 ms without it | — | N/A |
| NFR1.11 | u3 performance | freed slot bookable at once | test passes | `test_my_bookings_api.py` | build-and-test | Met |
| NFR3.5 | u3 reliability | started and ended against `api.now()`; time form (SQLite) | tests pass | `test_my_bookings*.py` | build-and-test | Met |
| NFR3.5-PG | u3 reliability | same time form on PostgreSQL | list times are `YYYY-MM-DDTHH:MM:SS`; 20 double-cancel rounds cancelled once each | `pg_overlap_check.py` PASS on postgres:17.6 | build-and-test | Met |
| NFR1.12 | u3 reliability | room id 2**70 or 0 gives 404 | test passes | `test_booking_api.py` | build-and-test | Met |
| NFR1.13 | u3 reliability | no Cancel offered after a 409 "started" | passes in jsdom only | `BookingRow.test.jsx` | — | Unverified |
| NFR4.4 | u3 reliability | `make verify` passes | exit 0 | test-results | build-and-test | Met |
| NFR5.10 | u3 scalability | no schema change | none added | u3 code-summary; `db.py` STEPS | build-and-test | Met |
| NFR5.9 | u3 scalability | ended bookings not listed | test passes | `test_my_bookings_db.py` | build-and-test | Met |
| S3.1 | u3 security | bound parameters; injection name lists nothing | test passes | `test_my_bookings_api.py` | build-and-test | Met |
| S3.2 | u3 security | only own bookings, exact name | tests pass | `test_my_bookings_api.py` | build-and-test | Met |
| S3.3 | u3 security | strict id text, 404 without a DB call | tests pass | `test_my_bookings.py` | build-and-test | Met |
| S3.4 | u3 security | check and delete in one transaction | double-cancel test: one 204, one 404 | `test_my_bookings_db.py` | build-and-test | Met |
| S3.5 | u3 security | errors leak no other user's data | tests pass | `test_my_bookings_api.py` | build-and-test | Met |
| S3.6 | u3 security | accepted id-existence signal is recorded | recorded | u3 security-requirements | nfr-requirements | Met |
| NFR2.5 | u3 reliability | every U3 error JSON, no FastAPI 422 | tests pass | `test_my_bookings_api.py` | build-and-test | Met |
| O3.1 | u3 observability | one request line per U3 call | test passes | log test | build-and-test | Met |
| O3.2 | u3 observability | no `X-User` in the log | test passes | log test | build-and-test | Met |
| NFR1.14 | u4 performance | day view p95 < 200 ms | p95 4.9 ms | u4 code-summary | code-generation | Met |
| NFR1.15 | u4 performance | finder p95 < 200 ms | p95 5.7 ms | u4 code-summary | code-generation | Met |
| NFR1.16 | u4 performance | one SQL statement per request | statement-count tests pass | `test_availability_db.py` | build-and-test | Met |
| NFR1.17 | u4 reliability | reads on `connect()`, never `write()` | tests and review pass | `test_availability_db.py`; code review READY | build-and-test | Met |
| NFR2.6 | u4 reliability | every U4 error JSON, no FastAPI 422 | tests pass | `test_availability_api.py` | build-and-test | Met |
| NFR3.6 | u4 reliability | slot and search time form; day end next 00:00 (SQLite) | tests pass | `test_availability*.py` | build-and-test | Met |
| NFR3.7 | u4 reliability | DST dates are 24-hour days | tests pass | `test_availability.py` | build-and-test | Met |
| NFR4.5 | u4 reliability | `make verify` passes, no assertion changed | exit 0 | test-results | build-and-test | Met |
| NFR5.13 | u4 reliability | PostgreSQL day-clipping and finder checks pass (also NFR3.6 on PostgreSQL) | day view clips 23:00 → 00:30 to 00:00–00:30; finder lists a room whose booking only touches | `pg_overlap_check.py` PASS on postgres:17.6 | build-and-test | Met |
| NFR5.11 | u4 scalability | no new table, column or index | none added | `db.py`; u4 code-summary | build-and-test | Met |
| NFR5.12 | u4 scalability | at most 96 rows a day | 96-booking test passes | `test_availability.py` | build-and-test | Met |
| S4.1 | u4 security | bound parameters; injection date gives 422 | test passes | `test_availability_api.py` | build-and-test | Met |
| S4.2 | u4 security | exact item keys, no `user_name` | tests pass | `test_availability_api.py` | build-and-test | Met |
| S4.3 | u4 security | raw text, ASCII digits, real dates | tests pass | `test_availability.py` | build-and-test | Met |
| S4.4 | u4 security | Book sends `X-User`; name form first | passes in jsdom only | `FindPage.test.jsx`, `RoomFinder.test.jsx` | — | Unverified |
| S4.5 | u4 security | text only, no raw HTML | no `innerHTML` use | source search | build-and-test | Met |
| S4.6 | u4 security | both routes answer without `X-User` | tests pass | `test_availability_api.py` | build-and-test | Met |
| O4.1 | u4 observability | one request line per U4 call | test passes | `test_availability_api.py` | build-and-test | Met |
| O4.2 | u4 observability | no `X-User` in U4 log lines | test passes | `test_availability_api.py` | build-and-test | Met |
| O4.3 | u4 observability | unexpected error via the U1 handler | U1 handler test passes | `test_api.py` | build-and-test | Met |
| NFR2.4 | u5 reliability | API errors stay JSON through nginx | not run | smoke check needs the deploy | deployment-execution | Unverified |
| NFR5.8 | u5 reliability | data survives `down` and `up` | not run | needs the deploy | deployment-execution | Unverified |
| NFR1.8 | u5 reliability | PostgreSQL guard and 20 rounds in CI and after a deploy | the checks pass on postgres:17.6 (the CI and deploy image); CI's own run is CI Pipeline's to set up | `pg_overlap_check.py` PASS | build-and-test | Met |
| NFR3.4 | u5 reliability | API container uses the laptop's `TZ` | `TZ` required in Compose; not seen running | smoke check needs the deploy | deployment-execution | Unverified |
| NFR4.3 | u5 reliability | CI runs `make verify` and builds images on every push | CI Pipeline, later in this plan, sets up CI to run these tests before merge | `aidlc-state.md`: ci-pipeline `[ ]` | ci-pipeline | N/A |
| S5.1 | u5 security | no secrets committed; `.env.example` with names, no values; Compose refuses an empty password | The Compose refusal and the ignore rule are in place. After loop-back 1 the person created `.env.example` from the prepared text; AI-DLC saw it appear but cannot read it, because the permission rule denies `./.env.*` | `docker-compose.yml`; a notice that `.env.example` changed; u5 code-summary | deployment-execution (the person runs `docker compose --env-file .env.example config` before the first deploy) | Unverified |
| S5.2 | u5 security | only nginx publishes a port | only `web` declares `ports` | `docker-compose.yml` review | build-and-test | Met |
| S5.3 | u5 security | API not root; nginx unprivileged | `USER app`; `nginx-unprivileged` image | Dockerfile review | build-and-test | Met |
| S5.4 | u5 security | pinned base images and exact installs | all tags pinned; `npm ci`; `==` pins | Dockerfile and `pyproject.toml` review | build-and-test | Met |
| S5.5 | u5 security | API user can create `btree_gist` | `db.migrate()` as the Compose `POSTGRES_USER` created it; the exclusion constraint exists | `pg_overlap_check.py` PASS; `pg_constraint` query | build-and-test | Met |
| S5.6 | u5 security | no repository secrets in CI | only the CI-only test password | `.github/workflows/ci.yml` review | build-and-test | Met |
| S5.7 | u5 security | Docker only for the deploy and CI | Makefile uses no Docker | `Makefile` review | build-and-test | Met |
| AC5.1-deploy | u5 smoke check (AC5.1.1–AC5.1.3) | health `{"status": "ok"}` and "API connected" through nginx on 8080 | not run | `smoke_check.py` needs the deploy | deployment-execution | Unverified |
| TC-TDD | Testing Contract (all units) | failing test before code, per behaviour | Red runs recorded in each unit | u1–u5 code-summaries | code-generation | Met |
| TC-GREEN | Testing Contract scope floor | existing suite stays green | 233 + 81 pass | test-results | build-and-test | Met |
| TC-ASSERT | team Testing Posture | no existing assertion changed | none changed (hook-protected); reviews found none | code reviews U1–U4 | code-generation | Met |
| TC-VERIFY | team Testing Posture | `make verify` before work lands on `main` | exit 0 | test-results | build-and-test | Met |
| TC-CI | Testing Contract / team Deployment | CI runs the checks before merge | CI Pipeline, later in this plan, sets up CI to run these tests before merge | `aidlc-state.md`: ci-pipeline `[ ]` | ci-pipeline | N/A |

Counts after loop-back 1 and the PostgreSQL run: 97 Met, 0 Not Met, 11 Unverified, 3 N/A. Of the Unverified targets:

- 4 need the Compose deploy: NFR2.4, NFR5.8, NFR3.4 and AC5.1-deploy. Deployment Execution owns them.
- 1 needs a failing step-2 upgrade on PostgreSQL (NFR5.7-PG). No later stage owns it.
- 1 needs the person to confirm the contents of `.env.example` (S5.1).
- 5 need a real browser.

## Readiness

| Readiness | Status | Why |
|---|---|---|
| Build-ready | Yes | `make verify` passes. |
| Test-ready | Yes | Every unit's tests pass, and the PostgreSQL checks pass on postgres:17.6. |
| Deployment-ready | Not yet proven | The deploy checks (nginx errors, data surviving a restart, `TZ` in the container, the 8080 smoke check) have not run; the first deploy is their first run. `.env.example` exists, but AI-DLC cannot read it. |

**The person accepted the failure** (2026-12-18) with these six targets open. See `test-results.md`, "Accepted failure".

## Known limitations

- **`.env.example` (S5.1).** The person created it by hand during loop-back 1, because this machine's permission rule blocks AI-DLC from writing or reading `.env.*` files. Its contents are the person's to confirm; `docker compose --env-file .env.example config` checks them before the first deploy.
- **PostgreSQL ran once, here.** At the person's request, the Compose `db` service (postgres:17.6) ran as a throwaway project `roombooker-pgcheck`. `pg_overlap_check.py` passed: schema step 2, `btree_gist`, the overlap guard, the U3 rounds and the U4 rounds. The container, network and volume were removed afterwards, and the deploy's `pgdata` volume was never touched. Not covered: step 2 failing on a PostgreSQL database whose rows already overlap (NFR5.7-PG). The psycopg `postgres` extra is now installed in the local `backend/.venv`.
- **No real browser.** Frontend behaviour was checked in jsdom only.
- `contract-summary.md` and `unit-of-work.md` do not yet show the U3 and U4 contract notes recorded in those code summaries: 409 for a started booking, 404 for bad ids, and `room_id` read as text.
- `backend/roombooker.egg-info/` (from `make setup`) is not git-ignored.
