# Room Booker: the commands the team runs. `make verify` is the one check for everything.

PYTHON := $(shell command -v python3.12 >/dev/null 2>&1 && echo python3.12 || echo python3)
VENV := backend/.venv
VENV_BIN := $(CURDIR)/$(VENV)/bin

.PHONY: setup backend frontend test verify

# Create backend/.venv, install the backend with its dev extras, install the frontend from the lockfile.
setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV_BIN)/python -m pip install -e './backend[dev]'
	cd frontend && npm ci

# Start the API on port 8000 with reload (SQLite file backend/roombooker.db unless DATABASE_URL is set).
# uvicorn's access log is off: the API writes its own one line per request (O1.1, O1.3).
backend:
	cd backend && $(VENV_BIN)/uvicorn roombooker.api:app --reload --port 8000 --no-access-log

# Start the Vite dev server on port 5173 (it forwards /api to port 8000).
frontend:
	cd frontend && npm run dev -- --port 5173

# Run the backend tests.
test:
	cd backend && $(VENV_BIN)/python -m pytest

# ruff, backend tests, frontend tests, frontend build; stops at the first failure.
verify:
	cd backend && $(VENV_BIN)/ruff check .
	cd backend && $(VENV_BIN)/python -m pytest
	cd frontend && npx vitest run
	cd frontend && npx vite build
