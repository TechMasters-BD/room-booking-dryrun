# Observability Design — U3 `u3-my-bookings`

Sources: `observability-requirements.md` (O3.1, O3.2) and `reliability-requirements.md` (U3 NFR Requirements); `functional-spec.md` (U3 Functional Design); U1's request-log middleware in `api.py`.

- Nothing new: U1's middleware already writes one line per request with method, path, status and milliseconds, e.g. `DELETE /api/bookings/7 204 3ms`.
- The middleware does not read headers, so `X-User` never reaches the log (O3.2). A test captures the log for one U3 call and checks the name is absent.
- Schema step 3 logs U1's "schema upgraded to version 3" once.
