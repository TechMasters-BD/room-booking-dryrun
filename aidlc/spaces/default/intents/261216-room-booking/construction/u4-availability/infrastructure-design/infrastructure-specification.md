# Infrastructure Specification — U4 `u4-availability`

Sources: `performance-design.md`, `security-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md` and `logical-components.md` (U4 NFR Design), `functional-spec.md` (U4 Functional Design), `components.md` (Availability), `contract-summary.md` (C1, C2), team practices (one Docker Compose deploy on the mob laptop, no cloud account), U5's `docker-compose.yml`, `frontend/nginx.conf` and `.github/workflows/ci.yml` as built.

U4 adds code only: two read routes and two pages inside the existing API and frontend. It adds no service, container, port, volume, secret or schema step.

## Deployment

| Facet | Choice | Rationale |
|---|---|---|
| Compute model | Unchanged: the `api` container (uvicorn, FastAPI) serves the two new routes; the `web` container (nginx) serves the two new pages in the built bundle | U4 is read-only code inside existing components (logical-components) |
| Networking | Unchanged: nginx `location /api/` already forwards `/api/rooms/available` and `/api/rooms/{id}/day`; `try_files` already serves `/day` and `/find` to the single-page app | No new path prefix |
| Storage | Unchanged: PostgreSQL `pgdata` volume in the deploy, SQLite file in development; no schema step (NFR5.11) | Reads use existing tables and U2 indexes |
| Environments | Development (`make backend` + `make frontend`, SQLite) and the one Compose deploy (PostgreSQL) | Team practice |
| IaC | Unchanged files: `docker-compose.yml`, both Dockerfiles, `nginx.conf` | Nothing to add |
| Sizing | Unchanged; at 50 rooms and 5,000 bookings each request is one query (NFR1.14–NFR1.16) | Hand timing proves the budget |

## Infrastructure Services

| Service | Role | Configuration | Notes |
|---|---|---|---|
| PostgreSQL 17.6 (`db`) | database | unchanged; U4 runs two read queries on `rooms` and `bookings` | GiST exclusion index (U2) serves the room and time filter |
| nginx (`web`) | web server and reverse proxy | unchanged | serves `/day` and `/find`; forwards `/api/` |
| API (`api`) | application | unchanged image recipe; new code only | reads on `connect()`, never `write()` |

## Shared Infrastructure

| Shared Resource | Owner Unit | Consumer Units | Access Boundary |
|---|---|---|---|
| `rooms`, `bookings` tables | U1 (tables), U2 (overlap guard) | U2, U3, U4 (read only) | only `backend/roombooker/db.py` |
| `api` container and `/api` prefix | U1 / U5 | U1–U4 | routes in `backend/roombooker/api.py` |
| `web` container and bundle | U1 / U5 | U1–U4 | pages in `frontend/src/` |
| CI `postgres` job | U5 | U2, U3, U4 | `backend/scripts/pg_overlap_check.py` |
