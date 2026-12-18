# Logical Components — U3 `u3-my-bookings`

Sources: `tech-stack-decisions.md`, `reliability-requirements.md`, `security-requirements.md`, `performance-requirements.md` (U3 NFR Requirements); `reliability-design.md` and `security-design.md` in this folder; `functional-spec.md` (U3 Functional Design); `contract-summary.md`.

| Component | File | New in U3 |
|---|---|---|
| Rules | `backend/roombooker/bookings.py` | `booking_id(text)`, `BookingIdInvalid`, `RoomOutOfRange` (range check in `read_booking`) |
| Data | `backend/roombooker/db.py` | schema step 3; `list_bookings_for(user, now)`; `cancel_booking(id, user, now)`; `BookingNotFound`, `NotYourBooking`, `BookingStarted`; `_time_out` |
| API | `backend/roombooker/api.py` | `GET /api/bookings/mine`, `DELETE /api/bookings/{booking_id}`; `RoomOutOfRange` → 404 in `create_booking` |
| PostgreSQL check | `backend/scripts/pg_overlap_check.py` | a double-cancel round |
| Client | `frontend/src/api.js` | `listMyBookings()`, `cancelBooking(id)` |
| Page | `frontend/src/pages/MyBookingsPage.jsx`, `frontend/src/components/BookingRow.jsx` | M4 states; route `/my-bookings` in `App.jsx` |
| Styles | `frontend/src/styles.css` | row and confirm styles |

```text
MyBookingsPage ──fetch(X-User)──► api.py ──► bookings.py (name, id checks)
                                        └──► db.py (list / cancel in write()) ──► SQLite | PostgreSQL
```
