# Infrastructure Specification — U2 `u2-book-a-room`

Sources: U2 `reliability-design.md` (schema step 2, `TZ`, PostgreSQL hand check), `performance-design.md` and `security-design.md` (no infrastructure needs beyond the guard index), `logical-components.md`, `functional-spec.md` (W4 schema step 2), `components.md` (Bookings, WebApp), `contract-summary.md` (C2), team Deployment practice (`team.md`), U1 `infrastructure-specification.md`.

U2 adds no service, port, container or cloud resource. It runs on U1's setup: `make backend` and `make frontend` with SQLite in development, and the U5 Docker Compose deploy (PostgreSQL, API, nginx on 8080) on the mob laptop.

## What U2 needs from the environment

| Need | Development (SQLite) | Compose deploy (PostgreSQL, built in U5) |
|---|---|---|
| Overlap guard | triggers and index created by schema step 2 in the SQLite file | `btree_gist` extension and exclusion constraint created by schema step 2; the API's database role must be allowed to create the extension (the Compose `POSTGRES_USER`, a superuser in the official image, is) |
| Clock for "not in the past" | the laptop's local time zone | the API container gets the laptop's zone as `TZ` (U5 adds it to the Compose file); the `python` base image includes the zone data |
| Upgrade of existing data | an existing `backend/roombooker.db` at version 1 is upgraded on the next `make backend` | the Compose database is upgraded when the new API image starts |
| Rollback | redeploy the previous `main` commit; the older build must still start on a version-2 database (settled in the U2 code plan) | same |

## Hand-off to U5

- Add `TZ` (the laptop's zone) to the API service in the Compose file.
- Keep the API connecting as the Compose superuser, or create `btree_gist` once as superuser before the first start.
- After the first deploy with U2, run `backend/scripts/pg_overlap_check.py` against the Compose PostgreSQL and record PASS (owner: the person running the U5 deploy).
