# Observability Requirements — U2 `u2-book-a-room`

Sources: U1 `observability-requirements.md` (one log line per request, no query string or body), U2 `rules.md` (BR4.10, BR4.11), `reliability-requirements.md` in this folder (NFR5.7).

| ID | Requirement | Pass check |
|---|---|---|
| O2.1 | Booking requests use U1's request log line (`POST /api/bookings 409 4ms`); no extra line per booking | pytest with the log capture, as in U1 |
| O2.2 | The log never contains the `X-User` name, the request body or other bookings' details | pytest asserts the captured line |
| O2.3 | Schema step 2 logs one line when it runs ("schema upgraded to version 2") and one clear line when it fails, before the API stops | pytest for SQLite |
| O2.4 | A 409 from the database guard is an expected answer and is not logged as an error; any other database error is logged once with its type (no data) and answered with 500 | pytest |

No metrics, dashboards or alerts: one laptop deploy watched by the team.
