# NFR Validation Matrix — Room Booker

PostgreSQL results are from run 2 (after the fix) in `test-results.md`. SQLite results are from Build and Test. "Busy laptop" means a load average of about 10 during the run.

| NFR | Target | Measured (PostgreSQL, 5 users) | Status |
|---|---|---|---|
| P1.1 | U1 routes p95 < 200 ms with up to 500 rooms | health 20.0; rooms list 98.1 (quiet) / 193.6 (busy); create room 85.8 | **Met** (little headroom for the list on a busy laptop) |
| P1.2 | Rooms page shows data within 1 s | not measured here (needs a browser); "API connected" and the room list showed at once on the deploy | **Unverified** (hand check) |
| P1.3 | `make verify` short enough for every commit | about 10 s for tests and build | **Met** |
| SC1.1 | up to 500 rooms with no change in design | 500 and 900 rooms listed, p95 < 200 ms | **Met** |
| SC1.2 | a handful of people at once, one API process | 5 at once, no 5xx in 3,200+ timed calls | **Met** |
| NFR1.1 | `POST /api/bookings` p95 < 200 ms (50 rooms, 5,000 bookings) | 79.5 | **Met** |
| NFR1.3 | a refused overlap doesn't hold a write lock past its insert | 20 clashing pairs finished at once; SQLite 20-round test < 10 s | **Met** |
| NFR1.4 | clashing requests: exactly one booking, every other request gets 409, never 500 | before the fix: 4 of 20 pairs gave 500 (deadlock). After: 20 of 20 gave 201 + 409; pg check 50 × 4 same slot passed 3 times | **Met after the fix** (live deploy still runs the old code until redeployed) |
| NFR1.5 | different rooms or touching slots don't block each other | the seed's 10 parallel bookers across 50 rooms all succeeded | **Met** |
| NFR1.9 | My bookings and cancel p95 < 200 ms | 93.9 / 62.2 | **Met** |
| NFR1.14 | day view p95 < 200 ms | 90.5 | **Met** |
| NFR1.15 | finder p95 < 200 ms | 117.8 | **Met** |
| NFR1.16 | one SQL statement per U4 request | pytest statement count (Build and Test) | **Met** (unchanged) |
| SLO | p95 < 200 ms, checked on each deploy (`slo-config.md`) | the A5 spot check holds on the throwaway copy | **Met** |

**Summary:** 13 met, 1 unverified (P1.2, needs a browser). One defect (NFR1.4 on PostgreSQL) was found and fixed test first. The fix reaches the live deploy after commit, push, green CI and a redeploy.

## Sources

- `test-results.md`, `load-test-plan.md` (this folder)
- `construction/u1-skeleton/nfr-requirements/performance-requirements.md`, `construction/u1-skeleton/nfr-requirements/scalability-requirements.md`
- `construction/u2-book-a-room/nfr-requirements/performance-requirements.md`
- `construction/u3-my-bookings/nfr-requirements/performance-requirements.md`
- `construction/u4-availability/nfr-requirements/performance-requirements.md`
- `construction/*/nfr-design/performance-design.md`, `construction/*/nfr-design/scalability-design.md`
- `operation/observability-setup/dashboards.md`, `operation/observability-setup/slo-config.md`
