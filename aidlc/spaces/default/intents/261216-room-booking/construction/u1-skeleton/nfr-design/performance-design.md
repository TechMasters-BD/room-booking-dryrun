# Performance Design — U1 `u1-skeleton`

Sources: `performance-requirements.md` and `scalability-requirements.md` (U1 NFR Requirements), `functional-spec.md` (U1), answers in `nfr-design-questions.md` (Q1 = A).

| Target | Design |
|---|---|
| P1.1 U1 routes under 200 ms | one connection per request (Q1), single indexed queries: list rooms is one `SELECT` ordered by `name_key` (indexed); create is one `INSERT`; health touches nothing |
| P1.2 Rooms page within 1 s | one `GET /api/rooms` call on page load; the whole list (≤ 500 rooms) in one response; no paging |
| P1.3 short `make verify` | backend tests use a temporary SQLite file per test; frontend tests mock `fetch` (no running server) |

No cache, no connection pool, no async database driver: the load is a handful of people. Speed is checked by hand at the U1 checkpoint: ten calls of each U1 route in the browser network tab, each under 200 ms.
