# Tracing Configuration — Room Booker

**There is no distributed tracing, by design.** A request goes browser → nginx → one API process → one PostgreSQL. It never fans out across services, so the API's request line is a complete trace: method, path, status and time.

- **Request path:** nginx forwards `/api/` to `api:8000`. The API logs one line per request. The database time is part of the line's total, because the routes make a single query or a few.
- **If a request is slow:** run the same call by hand with the backend's venv and httpx, and time it. For a slow query, run `EXPLAIN` in `psql` (`docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'`).
- **Revisit when:** a second service or an outside API is added, or a latency spot check finds p95 at 200 ms or more without a clear cause. OpenTelemetry would then be the first choice, because it needs no cloud account.

## Sources

- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md` (topology)
- `construction/u1-skeleton/nfr-design/observability-design.md`, `construction/u1-skeleton/nfr-design/performance-design.md`
- `construction/u4-availability/nfr-design/performance-design.md`
