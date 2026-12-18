# Unit Test Instructions — U5 `u5-packaging`

## Framework setup

- Backend: pytest in `backend/.venv`, as set up by `make setup`. The smoke-check tests use `httpx.MockTransport`; no server, no network, no Docker.
- Prerequisite: `make setup` has run once.

## Run this Unit's tests

Run from the workspace root:

```bash
cd backend && .venv/bin/python -m pytest tests/test_smoke_check.py
```

Before the test file exists, pytest reports it missing, which is the expected first Red.

The whole project check stays `make verify`.

Configuration checks (not unit tests), run where Docker is installed: `docker build backend`, `docker build frontend`, `docker compose --env-file <throwaway env file> config`. In CI these are the `images` job; the PostgreSQL guard is the `postgres` job.

The deploy itself (`docker compose up -d --build`, then `backend/.venv/bin/python backend/scripts/smoke_check.py`) is run by a person on the mob laptop, following `docs/deploy.md`.

## Expected coverage targets

No coverage floor: the team set no coverage minimum. The target is one test per smoke-check behaviour (about 10, listed in the plan), and the existing suite stays green.

## Mocking and stubbing

- The HTTP layer is an `httpx.MockTransport` handler per test, answering health, rooms, an unknown `/api` path, `/`, and the two bookings.
- The laptop clock is passed into `run()` as a fixed `datetime` (for example 2026-12-21 14:05 and 14:14 for the "next quarter is too close" case).
- Connection failure: the handler raises `httpx.ConnectError`.

## Test data

Each test builds its own canned answers; nothing is shared and nothing is written to disk.
