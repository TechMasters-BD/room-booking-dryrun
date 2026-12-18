# Monitoring Design — U2 `u2-book-a-room`

Sources: U2 `observability-design.md` (O2.1–O2.4), U1 `monitoring-design.md` (request log on standard output, watched in the terminal or `docker compose logs`).

- Booking requests appear in U1's one-line request log on standard output (`POST /api/bookings 201 12ms`). A 409 is normal traffic, not an alert.
- Schema step 2 writes one line on success ("schema upgraded to version 2") and one clear line before the API stops on failure; both appear in the `make backend` terminal or `docker compose logs api`.
- No dashboards, metrics or alerts: one laptop deploy watched by the team. The smoke check stays U1's `GET /api/health` through nginx.
