# Security Design — U4 `u4-availability`

Sources: `security-requirements.md` (S4.1–S4.6), `reliability-requirements.md` (NFR2.6), `functional-spec.md` and `rules.md` (BR9.1, BR9.2, BR10.1, BR10.2, BR11.2, BR11.3, review notes), `contract-summary.md` (C1 shared rules), `backend/roombooker/bookings.py` and `api.py` as built through U3.

## D1 — Raw-text parameters, own checks (S4.3, NFR2.6)

Every U4 parameter is declared as optional text in the route (`room_id: str`, `date: str | None`, `people: str | None`, `start: str | None`, `end: str | None`), so FastAPI never answers with its own 422; U4's checks give the messages in `rules.md`.

| Parameter | Check | Refusal |
|---|---|---|
| `room_id` | `availability.whole_number(text)`: `[0-9]{1,10}` full match, value 1…2147483647, returns the int or `None`. It uses the same pattern and bound as `bookings.booking_id`, but the route maps `None` to its own error. | 404 "Room not found." |
| `date` | full match `[0-9]{4}-[0-9]{2}-[0-9]{2}`, then a real date; reject the last representable date | 422 "Date must be like 2026-12-21." |
| `people` | `availability.whole_number(text)`; `None` → refusal | 422 "People must be a whole number of at least 1." |
| `start`, `end` | the U2 date-time parse made public (`parse_date_time`, renamed from `_parse_date_time`, which only `read_booking` uses), then `check_times(start, end, now)`. It deliberately keeps U2's `strptime` forms, so the finder accepts exactly what booking accepts. | 422 with the U2 message |

The ASCII pattern is checked before any number conversion, so `٥`, `+5`, `5_0` and `" 5"` never reach `int()`.

## D2 — Parameters only (S4.1)

Both queries (performance-design P1) are constants; every value is a bound parameter. A test sends `date=2026-12-21' OR '1'='1` (422) and a search with SQL text in `start` (422), then checks both tables are unchanged.

## D3 — No names out (S4.2)

The day query selects no `user_name`; the finder selects only `id, name, capacity`. Tests assert the exact keys of every item.

## D4 — Booking from the finder (S4.4)

The Find page uses the existing `createBooking` API call, which sends `X-User`; the U2 route applies the name rule, time rules and the database overlap guard. The page is behind the name form (BR11.2).

## D5 — Text only on the page (S4.5)

Room names, slot labels and messages are React text children; no `dangerouslySetInnerHTML`.

## D6 — Open read routes (S4.6)

The two routes read no `X-User`; tests call both without it and get 200. This exposes free and booked times only, accepted with the trusted-name limitation in `requirements.md`.
