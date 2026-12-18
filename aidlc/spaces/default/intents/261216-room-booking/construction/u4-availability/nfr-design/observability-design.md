# Observability Design — U4 `u4-availability`

Sources: `observability-requirements.md` (O4.1–O4.3), `backend/roombooker/api.py` (request-log middleware and error handler, U1–U3).

- **O4.1**: no new logging code; the existing middleware writes method, path, status and time for both routes. A test captures the log for one day view call.
- **O4.2**: the middleware logs the path without headers, so `X-User` never appears; a test sends `X-User: Sam` and asserts "Sam" is not in the log. Query values (date, people, times) are not personal data.
- **O4.3**: no U4 exception handler; unexpected errors go to the U1 handler (500 JSON, one log line with the stack).
- No metrics, traces or alerts (one machine, checked by hand).
