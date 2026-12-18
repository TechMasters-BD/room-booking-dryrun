# Load Test Plan — Room Booker

## Where (Q1 = A)

The load test runs on a throwaway copy of the deploy, never against the live one: rooms can't be deleted, so seeded data would stay forever.

| Part | Value |
|---|---|
| Compose project | `roombooker-perf`, from the project's `docker-compose.yml` |
| Services | `db` (postgres:17.6) and `api` (the deploy's image, rebuilt from the working tree). `web` is not started |
| Values | throwaway user, password and database given on the command line, with `--env-file /dev/null`, so `.env` is never read. `TZ=America/New_York`, the laptop's zone |
| Port | the API on `127.0.0.1:58000` only. Port 8080 and the live deploy are untouched |
| Clean-up | `docker compose -p roombooker-perf --env-file /dev/null down -v`, then the image is removed |

nginx is not in the path, so its own few milliseconds aren't counted. Its proxy adds little at this size; the live smoke check runs through nginx on every deploy.

## Data

- 500 rooms (P1.1's size). 50 of them hold 100 bookings each, 10 one-hour bookings a day over 10 days, so **5,000 bookings** (NFR1.1, NFR1.9, NFR1.14, NFR1.15).
- The bookings belong to 50 user names, about 100 each. They're seeded through the API, so they pass every rule.

## Load (Q2 = A: office shape)

- **5 users at once** (SC1.2, "a handful in one office"). **400 calls per route.**
- Routes timed: `GET /api/health`, `GET /api/rooms`, `POST /api/rooms`, `POST /api/bookings`, `GET /api/bookings/mine`, `DELETE /api/bookings/{id}`, `GET /api/rooms/{id}/day` and `GET /api/rooms/available`.
- Each route reports p50, p95, p99 and max (ms), plus the count of 5xx and of other unexpected answers.
- **A route passes when p95 < 200 ms, with no 5xx and no unexpected answer.**
- **Clashing bookings:** 20 pairs, each two people asking for the same room and hour at the same moment. **Passes when every pair gives one 201 and one 409** (NFR1.4).

## Tool

`monitoring/perf/load_run.py`: httpx and a thread pool, timed from the laptop. The `monitoring/` folder is git-ignored scratch, not app code. Run it with:

```bash
backend/.venv/bin/python monitoring/perf/load_run.py http://127.0.0.1:58000
```

## Not covered

- P1.2 (the Rooms page shows data within 1 s) needs a real browser. It stays a hand check.
- There is no stress or soak run (Q2 = A), and there is nothing to auto-scale: one API process, by design.

## Sources

- `construction/u1-skeleton/nfr-requirements/performance-requirements.md` (P1.1, P1.2), `construction/u1-skeleton/nfr-requirements/scalability-requirements.md` (SC1.1–SC1.3)
- `construction/u2-book-a-room/nfr-requirements/performance-requirements.md` (NFR1.1–NFR1.5)
- `construction/u3-my-bookings/nfr-requirements/performance-requirements.md` (NFR1.9, NFR1.10)
- `construction/u4-availability/nfr-requirements/performance-requirements.md` (NFR1.14–NFR1.16)
- `construction/*/nfr-design/performance-design.md`, `construction/*/nfr-design/scalability-design.md`
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/slo-config.md`
- `performance-validation-questions.md` (Q1 = A, Q2 = A, summary confirmed)
