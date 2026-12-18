# Observability Design — U2 `u2-book-a-room`

Sources: U2 `observability-requirements.md` (O2.1–O2.4), U1 `observability-design.md` (request log middleware in `api.py`, logger `roombooker`).

- **O2.1, O2.2**: no new log line per booking. U1's middleware logs `POST /api/bookings 409 4ms`: method, path, status, time; never headers, query or body, so the `X-User` name is never logged.
- **O2.3**: `migrate()` logs `schema upgraded to version 2` when it ran a step; the start-up failure path logs the `SchemaStepError` message (or the database error type for PostgreSQL) once before the API stops.
- **O2.4**: `BookingOverlap`, `RoomNotFound`, `CallerNameError` and `BookingInputError` are expected answers: logged only by the request line. Any other exception keeps U1's behaviour: one error line with the exception type and traceback, answer 500.
