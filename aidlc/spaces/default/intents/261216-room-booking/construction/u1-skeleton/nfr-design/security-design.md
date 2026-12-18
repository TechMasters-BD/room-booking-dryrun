# Security Design — U1 `u1-skeleton`

Sources: `security-requirements.md` and `observability-requirements.md` (U1 NFR Requirements), `rules.md` and `functional-spec.md` (U1), `contract-summary.md` (C1), answers in `nfr-design-questions.md` (Q3 = A).

## Identity

None in U1: health and rooms need no identity. `X-User` (trusted, no sign-in) arrives in U2; accepted limitation from the vision.

## Input validation (at the API boundary)

| Field | Check | Answer when broken |
|---|---|---|
| body | must be a JSON object | 422 `{"detail": "Request body must be a JSON object."}` |
| `name` | text; trimmed; 1 to 100 Unicode characters | 422 "Room name is required." / "Room name must be at most 100 characters." |
| `capacity` | JSON integer (booleans refused), 1 to 1000 | 422 "Capacity must be a whole number from 1 to 1000." |

This extends BR1.1 and BR1.2 with the upper limits set in NFR Requirements (S1.1, S1.2); the "at least 1" message becomes the "from 1 to 1000" message above.

Validation is done in the route with explicit checks (not FastAPI's default validation body), so every message is a plain English `detail`.

## Error handling (NFR2.1, NFR2.2)

One set of exception handlers in `api.py`:

- request validation errors → 422 `{"detail": "<first problem, in plain English>"}`
- HTTP errors (404 unknown path, 405 wrong method, raised 409) → same status, `{"detail": ...}`
- anything else → 500 `{"detail": "Something went wrong."}`; the traceback goes to the log only

## Data protection

| Concern | Design |
|---|---|
| SQL injection (S1.3) | every statement in `db.py` uses `?` (SQLite) or `%s` (psycopg) placeholders; values never formatted into SQL |
| Script injection (S1.5) | React renders text nodes only; no `dangerouslySetInnerHTML` |
| Secrets (S1.4) | `DATABASE_URL` read from the environment; never logged; `.gitignore` covers `*.db`, `.env`, `.env.*` |
| CORS (S1.7) | no CORS middleware; Vite dev proxy for `/api` |
| Logs (S1.6) | request log line has method, path, status, ms only |

## Name matching (Q3 = A)

`name_key` = trimmed name, Unicode case-folded in Python. A unique index on `name_key` makes the database refuse a duplicate on both engines; the insert's integrity error becomes 409 "A room with that name already exists." The original trimmed name is stored for display.
