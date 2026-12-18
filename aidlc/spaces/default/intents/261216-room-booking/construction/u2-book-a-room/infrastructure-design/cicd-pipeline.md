# CI/CD Pipeline — U2 `u2-book-a-room`

Sources: U1 `cicd-pipeline.md` (`make verify` locally before the squash commit; GitHub Actions in U5), U2 `scalability-design.md` and `reliability-design.md` (tests), team Testing Posture and Way of Working (`team.md`).

- **Before U2 lands on `main`**: `make verify` passes on the mob laptop (ruff, pytest including the SQLite overlap and 20-round concurrency tests, Vitest, vite build). One squash commit on `main`, pushed by a person.
- **No pipeline change in U2**: no new make target; the new tests are picked up by `pytest` and `vitest run` as they are.
- **PostgreSQL guard**: not part of `make verify` (decided in NFR Requirements, Q1 = A). It is checked by hand with `backend/scripts/pg_overlap_check.py` after the U5 deploy; U5's CI may add a PostgreSQL service later, which is U5's choice.
- **Deploy**: unchanged; by hand after CI is green (U5). Rollback is redeploying the previous `main` commit.
