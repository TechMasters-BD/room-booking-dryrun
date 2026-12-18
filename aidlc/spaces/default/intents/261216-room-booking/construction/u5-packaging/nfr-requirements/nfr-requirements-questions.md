# NFR Requirements Questions — U5 `u5-packaging`

Unit: Dockerfiles, `docker-compose.yml` (PostgreSQL, API, nginx on 8080), GitHub Actions running `make verify` and building both images, the deploy smoke check.

## Question 1
Where does the PostgreSQL password come from in the Compose deploy (no secrets in files)?

A) A `.env` file beside `docker-compose.yml` on the mob laptop, never committed (`.env` is already git-ignored); the repo has a `.env.example` with the variable names and no values; Compose refuses to start when the password is missing (Recommended)
B) Exported in the shell of the person who runs `docker compose up`; no file at all
X) Other (please specify)

[Answer]: A

## Question 2
U2's PostgreSQL overlap check (`backend/scripts/pg_overlap_check.py`) was planned as a by-hand run after the deploy. Should CI also run it?

A) Yes: the GitHub Actions job starts a throwaway PostgreSQL service and runs the check on every push, so the database guard is proven on PostgreSQL automatically; the by-hand run after deploy stays as the smoke check (Recommended)
B) No: by hand after each deploy only
X) Other (please specify)

[Answer]: A
