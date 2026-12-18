# NFR Design Questions — U1 `u1-skeleton`

Sources: the six files in `nfr-requirements/` (U1), `functional-spec.md` (U1), `contract-summary.md`, the review notes on NFR Requirements (iteration 1).

Settled: one API process, no cache, no pool sizing needs, same-origin calls, bound SQL parameters, one log line per request.

## Q1. [Architect] Database connections

A. Open one connection per request and close it after (a small helper in `db.py`); on SQLite switch foreign keys on for each connection; no pool. Simple and enough for one office (Recommended)
B. One shared connection for the whole process
C. A connection pool
X. Other (please specify)

[Answer]: A

## Q2. [Architect] How later units change the schema safely

A. A `schema_version` table and a list of numbered steps in `db.py`; on start the API runs, in one transaction, every step above the stored number. Steps may only add (tables, indexes, checks, triggers, constraints), so U2's PostgreSQL overlap constraint is step 2 and runs once on an existing database (Recommended)
B. Only create-if-missing statements, with existence checks for each later constraint
X. Other (please specify)

[Answer]: A

## Q3. [Architect] Case-insensitive room names on both databases

A. Python computes a `name_key` (trimmed name, Unicode case-folded) and the database keeps a unique index on `name_key`; the same in SQLite and PostgreSQL, works for non-ASCII names; the list sorts by `name_key` (Recommended)
B. A unique index on the database's own lower(name); SQLite lowers only A–Z, so "Ärzte" and "ärzte" would be two rooms on SQLite but one on PostgreSQL
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Connections: one per request, closed after; SQLite foreign keys on for every connection; no pool, no cache
- Schema: a `schema_version` table and numbered add-only steps in `db.py`, run once each on start in one transaction; U1 is step 1 (both tables); U2's overlap guard will be step 2. This replaces "create if missing" and reads "only adds", never "never alters"
- Room names: `name_key` = trimmed, Unicode case-folded name, unique index on it on both databases; the list sorts by `name_key`; names counted in Unicode characters (1 to 100)
- Errors: one handler turns every 4xx and 5xx into `{"detail": ...}` (also 404 and 405); capacity outside 1 to 1000 says "Capacity must be a whole number from 1 to 1000."
- Logging: one line per request on standard output, full traceback only in the log for a 500
- Speed check by hand at the checkpoint: ten calls of each U1 route, each under 200 ms

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
