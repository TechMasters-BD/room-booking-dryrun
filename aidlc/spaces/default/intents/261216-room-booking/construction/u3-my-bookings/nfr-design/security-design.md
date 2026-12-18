# Security Design — U3 `u3-my-bookings`

Sources: `security-requirements.md` (S3.1–S3.6, NFR2.5) and `reliability-requirements.md` (U3 NFR Requirements); `functional-spec.md` and `rules.md` (U3 Functional Design); `contract-summary.md`; project rules (`project.md`: plain SQL, `{"detail"}` errors).

| ID | Design |
|---|---|
| S3.1 | All SQL in `db.py` with `?` placeholders (U1's `sql()` turns them into `%s` for psycopg); values passed as a tuple. A test lists bookings for the name `'; DROP TABLE bookings; --` and gets `[]`, and the table still answers |
| S3.2 | `caller_name(x_user)` (U2) gives the trimmed name; every U3 query filters on `user_name = ?` with that exact value |
| S3.3 | `bookings.booking_id(text)`: `re.fullmatch(r"[0-9]{1,10}", text)` (ASCII only), then `1 <= int(text) <= 2147483647`, else `BookingIdInvalid` → 404 "Booking not found." The route declares `booking_id: str`, so FastAPI never answers 422 for it |
| S3.4 | Owner and start are part of the `DELETE ... WHERE` (reliability R2), so the check and the delete cannot be split |
| S3.5 | 403 body is the fixed text "You can only cancel your own bookings."; nothing from the stored row is echoed |
| S3.6 | 403 vs 404 kept as AC3.2.2 asks; recorded as accepted |
| NFR2.5 | Every new error goes through U1's `HTTPException` handler, so it is `{"detail": ...}`; tests assert the JSON shape for 400, 403, 404 and 409 |

## Contract change (FD review Major, NFR review Minor)

`DELETE /api/bookings/{booking_id}` gains a 409 answer, and a non-numeric or out-of-range id answers 404. This closes open question C1. The change is listed in U3's `code-summary.md` under "Contract changes" so Build and Test checks against it; `contract-summary.md` and `unit-of-work.md` are not edited from inside this unit.
