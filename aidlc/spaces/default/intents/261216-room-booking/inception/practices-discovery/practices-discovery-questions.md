# Practices Discovery — Questions

These questions settle how this project is worked on, tested, shipped and styled.
Suggested answers come from the framework defaults and from `docs/technical-environment.md`
(where that file already says something, the suggestion follows it).

## Q1. [Release engineer] How finished work reaches `main`
Each piece of work is squash-merged into `main` as one commit, with no long-lived branches. How should it get there? (I can't push to GitHub from here, so any push is done by a person.)

A. By pull request on GitHub into `main` (framework default)
B. Merge locally on the mob laptop, then a person pushes `main` directly
C. Commit straight on `main` locally, a person pushes when ready
X. Other (please specify)

[Answer]: C

## Q2. [Release engineer] Deploying and rolling back
`docs/technical-environment.md` says CI (GitHub Actions) runs `make verify` and builds both images on every push, and the deploy is Docker Compose on the mob laptop (PostgreSQL, API, nginx on port 8080), with no cloud account. Is this the deploy practice?

A. Yes: a person deploys with Docker Compose after work lands and CI is green; roll back by redeploying the previous `main` commit, keeping database changes additive
B. Yes, but redeploy automatically on every merge to `main`
C. Use the framework default instead (auto-deploy to staging, manual approval for production)
X. Other (please specify)

[Answer]: A

## Q3. [Quality engineer] When tests get written
`docs/technical-environment.md` says "Write the test first for every behaviour. Never change an existing assertion to make a test pass." The framework default is to write tests after the code.

A. Tests first (TDD): a failing test before the code for each behaviour; no coverage minimum for the workshop
B. Tests first, plus an 80% line-coverage minimum
C. Tests after the code (framework default)
X. Other (please specify)

[Answer]: A

## Q4. [Developer] Build a thin end-to-end slice first?
A walking skeleton is a minimal version that runs the whole way through, built first to prove the pieces connect before the real features go in. Here it would be `GET /api/health` returning `{"status": "ok"}` plus an "API connected" badge on the page, proved by `make verify`.

A. Yes, build that slice first
B. No, go straight to the room and booking features
X. Other (please specify)

[Answer]: X. Yes, the skeleton is unit U1 and includes the backend and frontend projects, the Makefile with make verify, GET /api/health returning {"status": "ok"} with the "API connected" badge, all database tables (rooms and bookings), the create and list rooms API and the Rooms page. make verify must pass at its checkpoint.

## Q5. [Developer] Code style tools
ruff already checks the Python code. What else?

A. Add `ruff format` for Python and Prettier for the JavaScript; lint or format failures fail `make verify` and block merging
B. ruff check only (as the tech doc says); no formatters
C. ruff check + `ruff format` + ESLint + Prettier, all blocking
X. Other (please specify)

[Answer]: B

## Q6. [Developer] Multiple languages
Your general instructions say every app is multilingual from the start: all user-facing text from language files (English default), locale-aware dates, and CI failing on hard-coded strings. The project docs don't mention it, and it adds real work to a small workshop app.

A. Yes, build it multilingual as your general instructions say (English language files, `make verify` checks for hard-coded strings and missing keys)
B. Lighter: put user-facing text in one English language file, but no CI check for hard-coded strings
C. No, plain English strings for this workshop app
X. Other (please specify)

[Answer]: C

## Q7. [Developer] Hard rules to always enforce (select all that apply)
These are written in `docs/technical-environment.md`. Which should become rules the team always enforces?

A. Use `httpx`, never `requests`; no ORM for the booking rule (plain SQL with a constraint); no CSS framework or UI kit; no TypeScript; no Docker for local development
B. The database itself enforces that bookings never overlap (on SQLite and PostgreSQL), not only a Python check
C. Never change an existing test assertion to make a test pass
D. Every endpoint returns errors as JSON `{"detail": "<message>"}`
X. Other (please specify)

[Answer]: A, B, C, D

## Consolidated Summary Confirmation

- Work is committed straight on `main` locally; a person pushes when ready (squash-merge, no long-lived branches)
- A person deploys with Docker Compose on the mob laptop after work lands and CI is green; roll back by redeploying the previous `main` commit, keeping database changes additive
- Tests first (TDD) for every behaviour; no coverage minimum
- Build the thin end-to-end slice first as unit U1: the backend and frontend projects, the Makefile with `make verify`, `GET /api/health` returning `{"status": "ok"}` with the "API connected" badge, all database tables (rooms and bookings), the create and list rooms API and the Rooms page; `make verify` must pass at its checkpoint
- Code style: ruff check only, no formatters
- Plain English strings; the app is not multilingual for this workshop
- Hard rules: the tool and library bans (httpx not requests, no ORM for the booking rule, no CSS framework, no TypeScript, no Docker for local dev); the database prevents overlapping bookings; never change an existing test assertion; errors are always `{"detail": ...}` JSON

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct

## Requested Changes Feedback

[Answer]: Change the walking skeleton practice: the skeleton is unit U1 and includes the backend and frontend projects, the Makefile with make verify, GET /api/health returning {"status": "ok"} with the "API connected" badge, all database tables (rooms and bookings), the create and list rooms API and the Rooms page. make verify must pass at its checkpoint.
