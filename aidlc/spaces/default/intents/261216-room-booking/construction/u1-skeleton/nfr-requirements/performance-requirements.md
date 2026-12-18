# Performance Requirements — U1 `u1-skeleton`

Sources: `functional-spec.md` and `rules.md` (U1), `requirements.md`, answers in `nfr-requirements-questions.md` (Q1 = A).

Requirements Analysis set no inception performance NFR; these targets come from Q1 and carry local IDs (P1.x).

| ID | Requirement | Target | How checked |
|---|---|---|---|
| P1.1 | `GET /api/health`, `GET /api/rooms`, `POST /api/rooms` response time | under 200 ms at the 95th percentile on the mob laptop with up to 500 rooms | by hand at the U1 checkpoint (browser network tab) |
| P1.2 | Rooms page shows data | within 1 second of page load | by hand at the checkpoint |
| P1.3 | `make verify` run time | stays short enough to run before every commit (no fixed number) | observed by the mob |

No load test, caching or pagination in U1: one office, a handful of users, a few hundred rooms at most.
