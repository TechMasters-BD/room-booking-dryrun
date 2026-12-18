# CI/CD Pipeline — U3 `u3-my-bookings`

Sources: `reliability-design.md`, `security-design.md`, `performance-design.md`, `logical-components.md` (U3 NFR Design); `infrastructure-specification.md` and `monitoring-design.md` in this folder; `functional-spec.md`; `components.md`; `contract-summary.md`; U5's `.github/workflows/ci.yml` as built; team practice (`make verify` before work lands; a person pushes and deploys).

No change to the workflow file. U3 is covered by the existing jobs:

| Job | What it proves for U3 |
|---|---|
| `verify` | all U3 pytest and Vitest tests, including the SQLite double-cancel test and the `EXPLAIN QUERY PLAN` check, plus ruff and the frontend build |
| `postgres` | `pg_overlap_check.py` with U3's new double-cancel round: two threads cancel one booking, exactly one succeeds; list times come back as `YYYY-MM-DDTHH:MM:SS` |
| `images` | both images still build |

Deploy: as U5's `docs/deploy.md`, by a person after CI is green; the schema step runs on start.
