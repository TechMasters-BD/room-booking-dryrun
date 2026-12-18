# Business Rules — U3 `u3-my-bookings`

Sources: `stories.md` (US3.1 AC3.1.1–AC3.1.3, US3.2 AC3.2.1–AC3.2.3), `requirements.md` (FR3.1, FR3.2, FR4.1, NFR3), `contract-summary.md` (open question C1, error shape), `entities.md` in this folder, answers in `functional-design-questions.md` (Q1–Q3 = A), project rule: every error is JSON `{"detail": "<message>"}`.

## List my bookings — `GET /api/bookings/mine`

- **BR6.1** `X-User` is required and read exactly as U2 does: trimmed, 1–100 characters; missing or blank → 400 "Your name is required."; over 100 → 400 "Your name must be at most 100 characters." (FR4.1, AC3.1.3)
- **BR6.2** Only bookings whose stored owner equals the trimmed name exactly are returned; "Sam" does not see "sam"'s bookings (Q3 = A, AC3.1.1)
- **BR6.3** Only bookings that have not ended are returned: `end > now` (Q2 = A)
- **BR6.4** Order: start ascending, then id ascending (AC3.1.1)
- **BR6.5** No bookings → 200 with `[]` (AC3.1.2)

## Cancel a booking — `DELETE /api/bookings/{booking_id}`

Checks run in this order; the first that fails answers:

- **BR7.1** `X-User` as BR6.1 → 400
- **BR7.2** `booking_id` not a whole number, or outside 1 … 2147483647 (the database's integer range) → 404 "Booking not found." (no database call; also stops the huge-id 500 seen in U2's review)
- **BR7.3** no booking with that id → 404 "Booking not found." (AC3.2.3)
- **BR7.4** the booking's owner is not the caller exactly → 403 "You can only cancel your own bookings." and nothing changes (AC3.2.2)
- **BR7.5** the booking has started (`start <= now`) → 409 "This booking has already started." and nothing changes (Q1 = A, closes C1)
- **BR7.6** otherwise the row is deleted → 204 with no body; the slot is free to book again at once (AC3.2.1)
- **BR7.7** the lookup and the delete happen in one write transaction (U2's `write()`), so two cancels of the same booking give one 204 and one 404

## Room id range in U2 (carried from U2's code review)

- **BR7.8** `POST /api/bookings` with a `room_id` outside 1 … 2147483647 answers 404 "Room not found." instead of 500 (same range rule as BR7.2; a small fix in U2's `read_booking`)

## Page — My bookings (M4)

- **BR8.1** Loads with `GET /api/bookings/mine`, sending `X-User`; the name gate appears first if no name is stored (as on Book)
- **BR8.2** Rows show room, start and end as `YYYY-MM-DD HH:MM`, earliest first
- **BR8.3** Upcoming rows show Cancel; in-progress rows show "In progress" and no Cancel (Q1 = A). The page uses the browser's clock only to decide which button to show; the API decides
- **BR8.4** Cancel turns the row into "Cancel this booking?" with "Yes, cancel" and "No"; one row confirms at a time
- **BR8.5** Yes → `DELETE`; 204 removes the row and shows "Booking cancelled."; any error shows the API `detail` next to the row and the row stays; network failure shows "API not reachable"
- **BR8.6** Empty list → "You have no bookings yet." with a link to Book
