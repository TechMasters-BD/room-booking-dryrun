# Performance Validation Questions

## Already known

- **Targets:** every API route answers in **p95 under 200 ms** on the mob laptop.
  - Routes and data sizes: P1.1 (U1 routes, up to 500 rooms); NFR1.1 (booking), NFR1.9 (My bookings and cancel), NFR1.14 (day view) and NFR1.15 (finder), each with 50 rooms and 5,000 bookings.
  - P1.2: the Rooms page shows its data within 1 s.
  - Concurrent clashing bookings leave exactly one booking (NFR1.4).
- **Expected traffic:** a handful of people in one office (SC1.2), on one API process. There is no auto-scaling to test.
- **Measured so far:** only on **SQLite** scratch files, with no nginx in front. For example, U4 measured the day view at p95 4.9 ms and the finder at p95 5.7 ms. On PostgreSQL, the 20-round concurrency checks passed in CI and on the deploy, but nothing was timed there.
- **Gap:** no timing exists on PostgreSQL, the database the deploy uses.
- **The live deploy is not a test bed.** Rooms can't be deleted, so seeding 50 rooms and 5,000 bookings there would leave them in the real data for good.

## Question 1

Where should the load test run?

A. On a throwaway copy: `docker compose -p roombooker-perf run` starts its own `db` and `api` (PostgreSQL 17.6, the same images) with throwaway values instead of `.env`. The API is published on `127.0.0.1:58000` only, and `web` is not started, so port 8080 and the live deploy are untouched. A timing script on the laptop, using httpx, seeds the data and measures. Afterwards `docker compose -p roombooker-perf down -v` removes it all. Each docker command is shown before it runs. This is a second exception to "Docker only for the deploy", in the same spirit as the Build and Test PostgreSQL run (Recommended)
B. Against the live deploy through nginx. It's the most realistic, but the 50 rooms and 5,000 bookings stay in the real data
C. No new run: accept the SQLite timings from Build and Test, and record PostgreSQL as not measured
X. Other (please specify)

[Answer]: A

## Question 2

What load should it apply?

A. The office shape: 5 users at once, 400 calls per route, reporting p50, p95 and p99 and the error count. It passes when p95 is under 200 ms and no call returns a 5xx. Bookings run once more with 20 clashing pairs, expecting one 201 and one 409 per pair (Recommended)
B. The same, plus a stress step at 20 and then 50 users at once, to find where p95 crosses 200 ms
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- **Where (Q1 = A):** a throwaway Compose project `roombooker-perf` runs `db` (postgres:17.6) and `api` (the deploy image). It uses throwaway values on the command line, never `.env`. The API is published only on `127.0.0.1:58000`, with no `web`. Each docker command is shown first, and `docker compose -p roombooker-perf down -v` removes it all at the end. The live deploy and its `pgdata` are untouched. nginx is skipped, so its few milliseconds are not counted.
- **Data:** 50 rooms and 5,000 bookings, made through the API, plus 500 rooms for the P1.1 rooms list.
- **Load (Q2 = A):** 5 users at once, 400 calls per route. Routes timed: health, rooms list, create room, create booking, My bookings, cancel, day view and finder. Each reports p50, p95 and p99 and errors. A route passes when p95 is under 200 ms with no 5xx. Then 20 clashing booking pairs, expecting one 201 and one 409 each.
- **Timing script:** written to `monitoring/perf/load_run.py`, which is git-ignored scratch, not app code. It uses httpx only.
- **Not covered:** P1.2 (the Rooms page within 1 s in a real browser). It stays Unverified, as before.
- **Files to write:** `load-test-plan.md`, `test-results.md` and `nfr-validation-matrix.md`.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
