# Logical Components — U1 `u1-skeleton`

Sources: `tech-stack-decisions.md` (U1 NFR Requirements), `functional-spec.md` (U1), `contract-summary.md` (C1, C2), the other design files in this folder.

| Component | Where | Holds | Failure domain |
|---|---|---|---|
| Browser app | `frontend/` (React, Vite) | no data; calls `/api` | one tab; shows "API not reachable" when the API is down |
| Dev proxy | Vite dev server (`vite.config.js`) | forwards `/api` to `:8000` | development only |
| API process | `backend/roombooker/api.py` (FastAPI, uvicorn on `:8000`) | routes, validation, error handlers, request log | all routes; health fails only if this process is down |
| Database module | `backend/roombooker/db.py` | connections, schema steps, SQL | every route except health |
| Database | SQLite file (development) or PostgreSQL (deploy, U5) | rooms, bookings, schema_version | all stored data |

```mermaid
graph LR
  Browser -->|/api via Vite proxy| API
  API -->|health: no database| API
  API --> DB[db.py]
  DB --> Store[(SQLite or PostgreSQL)]
```

Text alternative: the browser calls the API through the Vite proxy; health answers inside the API; every other route goes through `db.py` to SQLite or PostgreSQL.

Shared resources: the database is shared by every unit through `db.py` only (C2). Blast radius: a database outage breaks rooms routes but not health, so the badge can say "API connected" while rooms fail with a `detail` message (shallow health, ADR-004).
