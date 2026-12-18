# Entities — U3 `u3-my-bookings`

Sources: `components.md` (Bookings component owns Booking), `contract-summary.md` (Booking schema; `GET /api/bookings/mine`, `DELETE /api/bookings/{booking_id}`), `unit-of-work.md` (U3), `stories.md` (US3.1, US3.2), `requirements.md` (FR3, FR4.1, NFR3), answers in `functional-design-questions.md` (Q1–Q3 = A).

U3 adds no table and no column. It reads and deletes rows of the `bookings` table that U1 created and U2 guards.

## Booking (as U3 sees it)

| Field | Stored as | API shape | Notes |
|---|---|---|---|
| `id` | `bookings.id` | `id` (integer) | |
| room | `bookings.room_id` joined to `rooms.name` | `room_id`, `room_name` | same shape as U2's `POST /api/bookings` answer |
| owner | `bookings.user_name` | `user` | the trimmed `X-User` name U2 stored; matched exactly (Q3 = A) |
| start | `bookings.start_at` | `start` `YYYY-MM-DDTHH:MM:SS` | local office time (NFR3) |
| end | `bookings.end_at` | `end` `YYYY-MM-DDTHH:MM:SS` | |

## Derived states (no stored status)

| State | Rule (now = the API machine's local time, `api.now()`) |
|---|---|
| upcoming | `now < start` — listed, can be cancelled |
| in progress | `start <= now < end` — listed, cannot be cancelled |
| ended | `end <= now` — not listed, cannot be cancelled |

Cancelling deletes the row; no cancelled status or history is kept (requirements, accepted assumption).
