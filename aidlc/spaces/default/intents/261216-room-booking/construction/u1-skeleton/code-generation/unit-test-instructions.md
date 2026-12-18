# Unit Test Instructions — U1 `u1-skeleton`

## Framework setup

- Backend: pytest with FastAPI's test client (httpx), installed by `make setup` into `backend/.venv` from `backend/pyproject.toml` (`dev` extra). Config in `backend/pyproject.toml` (`[tool.pytest.ini_options]`).
- Frontend: Vitest with jsdom, Testing Library and jest-dom, installed by `npm ci` in `frontend/`. Config in the `test` section of `frontend/vite.config.js`; setup file `frontend/src/test/setup.js`.
- Prerequisite: `make setup` has run once (Python 3.12+ and Node.js on the path). No database server, no Docker.

## Run this Unit's tests

Run each command from the workspace root.

Backend (U1 only):

```bash
cd backend && .venv/bin/python -m pytest tests/test_db.py tests/test_rooms.py tests/test_api.py
```

Frontend (U1 only):

```bash
cd frontend && npx vitest run src/api.test.js src/components/ApiBadge.test.jsx src/pages/RoomsPage.test.jsx
```

Both commands are runnable after Step 2 of the plan (runners ready), before the first failing test is written.

The whole project check stays `make verify` (ruff, all backend tests, all frontend tests, frontend build).

## Expected coverage targets

No coverage floor: the team set no coverage minimum for this workshop app. The target is one test per U1 rule or acceptance criterion (about 30 tests, listed in the plan), and the existing suite stays green.

## Mocking and stubbing

- Backend: no mocks for the database; every test uses a real SQLite file in a temporary folder (`ROOMBOOKER_DB_PATH` set by the `conftest.py` fixture). The forced-failure test for the 500 body replaces one `db` function with one that raises.
- Frontend: `fetch` is replaced with `vi.fn()` per test (resolved responses for 200/201/409/500, rejected promise for network failure); no real server.

## Test data

Rooms are created inside each test ("Atlas" 8, "Boreal" 12). Each backend test starts from an empty database file; nothing is shared between tests. No fixtures files.
