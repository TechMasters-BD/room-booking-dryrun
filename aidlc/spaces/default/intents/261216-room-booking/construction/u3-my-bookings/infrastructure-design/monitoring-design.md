# Monitoring Design — U3 `u3-my-bookings`

Sources: `observability-design.md`, `reliability-design.md` and `performance-design.md` (U3 NFR Design); `infrastructure-specification.md` in this folder; `contract-summary.md`; U5's `monitoring-design.md` approach (what a person sees on the laptop).

- U3 requests show in `docker compose logs api` as U1's one line, e.g. `GET /api/bookings/mine 200 4ms`, `DELETE /api/bookings/7 204 3ms`; no names are logged.
- The first start after the U3 deploy logs "schema upgraded to version 3" once.
- A spike of 409s on DELETE means people try to cancel started bookings; a 5xx on either endpoint is a bug.
- U5's smoke check is unchanged; `docs/deploy.md` gains one by-hand line: open My bookings and see the smoke test's future booking listed under the name `smoke-check`, then cancel it (this also clears the booking the smoke check leaves behind).
