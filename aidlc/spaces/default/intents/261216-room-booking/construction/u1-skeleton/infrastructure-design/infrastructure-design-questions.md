# Infrastructure Design Questions — U1 `u1-skeleton`

Sources: the six NFR design files (U1), `components.md`, `functional-spec.md` (U1), `contract-summary.md`, `unit-of-work.md` (U1 and U5), team Deployment practice.

Settled: no cloud account; development runs on the mob laptop with SQLite (`make backend`, `make frontend`), no Docker locally; the Docker Compose deploy (PostgreSQL, API, nginx on 8080) and the GitHub Actions workflow are U5's work; a person pushes and deploys.

## Q1. [Platform] When the GitHub Actions check arrives

A. As planned in U5: in U1 the pipeline is `make verify` run on the mob laptop before the squash commit on `main`; U5 adds the GitHub Actions workflow (make verify plus both image builds) (Recommended)
B. Add a small GitHub Actions workflow running `make verify` now in U1; U5 adds the image builds to it
X. Other (please specify)

[Answer]: A

## Q2. [Platform] How tools are installed on the laptop

A. `make setup` creates `backend/.venv` with `python -m venv` and installs the backend from `pyproject.toml` (dev extras: pytest, httpx, ruff); the frontend uses `npm ci` with a committed `package-lock.json`; versions pinned to exact numbers (Recommended)
B. Same, but with version ranges instead of exact pins
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- U1 runs only on the mob laptop: API on `localhost:8000` (uvicorn, SQLite file `backend/roombooker.db`), frontend on the Vite dev server proxying `/api`; no Docker, no cloud
- Pipeline in U1: `make verify` (ruff, pytest, Vitest, Vite build) on the laptop before the one squash commit on `main`; a person pushes; GitHub Actions and the Compose deploy come in U5
- Tools: `make setup` builds `backend/.venv` from `pyproject.toml` and runs `npm ci` from a committed lockfile; exact version pins
- Monitoring in U1: the request log on the terminal and the API badge; no alerts or dashboards
- Git-ignored: `backend/.venv`, `*.db`, `frontend/node_modules`, `frontend/dist`, `.env`, `.env.*`

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
