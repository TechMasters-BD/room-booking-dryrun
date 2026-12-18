# NFR Requirements Questions — U2 `u2-book-a-room`

## Question 1
How strongly should the "never double-booked" guarantee (NFR1, AC2.3.4) be tested?

A) In `make verify` on SQLite: two threads post overlapping bookings at the same moment, repeated 20 times, and every round leaves exactly one booking and one 409 (never a 500). On PostgreSQL the same test runs by hand against the Compose database in U5 (Recommended)
B) SQLite only, one round
C) Both engines in `make verify`, which needs a PostgreSQL on every machine that runs it
X) Other (please specify)

[Answer]: A

## Question 2
Which clock decides "now" for "cannot start in the past" (BR4.8)?

A) The API machine's local time. In development that is the laptop's own zone; the Compose deploy passes the laptop's time zone to the API container (`TZ`), so the API and the browser agree (Recommended)
B) A fixed office time zone setting (`OFFICE_TZ`, for example `Europe/Berlin`) used by the API wherever it runs
X) Other (please specify)

[Answer]: A
