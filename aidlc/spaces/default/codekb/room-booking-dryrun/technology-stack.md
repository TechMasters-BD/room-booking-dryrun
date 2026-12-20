# Technology Stack: Room Booker

Versions come from `backend/pyproject.toml` and `frontend/package.json`, which pin exact versions, and from the Docker and CI files.

## Languages

| Language | Version | Where |
|---|---|---|
| Python | >= 3.12 (images: 3.12) | `backend/` |
| JavaScript (ES modules, JSX) | Node.js 24 for tooling | `frontend/` (TypeScript is forbidden by the project rules) |
| CSS | plain CSS3, custom properties | `frontend/src/styles.css` only (CSS frameworks and UI kits are forbidden) |
| SQL | SQLite and PostgreSQL dialects | `backend/roombooker/db.py` |

## Backend

| Library | Version | Purpose |
|---|---|---|
| FastAPI | 0.168.3 | HTTP API |
| uvicorn | 0.58.0 | ASGI server |
| sqlite3 | stdlib | development database |
| psycopg[binary] | 3.3.10 | PostgreSQL driver (`postgres` extra; deploy image and CI only) |
| setuptools | 84.2.1 | build backend |
| pytest | 9.2.0 | tests (dev extra) |
| httpx | 0.29.0 | test client and the only HTTP client in scripts (dev extra; `requests` is forbidden) |
| ruff | 0.17.8 | lint: rules E, F, I, B; line length 100 (dev extra) |

## Frontend

| Library | Version | Purpose |
|---|---|---|
| react, react-dom | 18.3.1 | UI |
| vite | 8.4.4 | dev server on 5173 (proxies `/api` to 8000) and build |
| @vitejs/plugin-react | 6.3.1 | JSX transform |
| vitest | 5.1.2 | test runner (jsdom environment, `src/test/setup.js`) |
| jsdom | 31.3.0 | DOM for tests |
| @testing-library/react | 16.3.3 | component tests |
| @testing-library/user-event | 14.6.15 | user interaction in tests |
| @testing-library/jest-dom | 8.0.0 | DOM matchers |

There is no router library, no state library, no CSS framework, no font package, no icon library, no ESLint and no Prettier.

## Data

- **SQLite file.** `backend/roombooker.db`, or `ROOMBOOKER_DB_PATH`, when `DATABASE_URL` is unset.
- **PostgreSQL 17.6.** Used when `DATABASE_URL=postgresql://...`. Needs the `btree_gist` extension for the exclusion constraint.

## Infrastructure and Tooling

| Item | Version | Purpose |
|---|---|---|
| Docker Compose | - | the one deploy, on the mob laptop (db, api, web) |
| python image | 3.12-slim (+ tzdata) | API image |
| node image | 24-slim | frontend build stage |
| nginxinc/nginx-unprivileged | 1.29-alpine | serves the frontend on 8080 and proxies `/api/` |
| postgres image | 17.6 | deploy database and CI service |
| GitHub Actions | checkout v5, setup-python v6, setup-node v5 | CI on every push |
| GNU Make | - | `setup`, `backend`, `frontend`, `test`, `verify` |

## Design Inputs (docs/ui)

- **Font.** Inter, weights 400, 500, 600 and 700. The mockups load it from the Google Fonts CSS API. The app does not have it today.
- **Palette.** See business-overview.md.
