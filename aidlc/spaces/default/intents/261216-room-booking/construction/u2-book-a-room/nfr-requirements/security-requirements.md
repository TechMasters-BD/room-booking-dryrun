# Security Requirements — U2 `u2-book-a-room`

Sources: `requirements.md` (FR4.1, NFR2, accepted limitation: no sign-in), `contract-summary.md` (C1 shared rules: trusted `X-User`, `{"detail"}` errors), U2 `rules.md` (BR4.1–BR4.3, BR5.1, BR5.2), U1 `security-requirements.md` (S1.x).

Identity is the trusted `X-User` header. Anyone on the network can claim any name; that is an accepted limitation of this workshop app, not a defect.

| ID | Requirement | Pass check |
|---|---|---|
| NFR2.3 | Every U2 error is `{"detail": "<message>"}`: 400 name, 404 room, 409 overlap, 422 body and time rules; a database error other than the overlap refusal is the U1 500 "Something went wrong." | pytest asserts the body of each case |
| S2.1 | `X-User` is trimmed and must be 1–100 characters; missing or blank is 400 "Your name is required.", longer is 400 "Your name must be at most 100 characters." | pytest for missing, blank, spaces only, 100 and 101 characters |
| S2.2 | The stored `user_name` is exactly the trimmed header; owner matching later (U3) is exact and case-sensitive | pytest reads the row back |
| S2.3 | The body is validated before any database call: JSON object, integer `room_id` (a boolean is not an integer), `start` and `end` as real calendar date-times; anything else is 422 | pytest for a list body, a string `room_id`, `true`, `2026-02-30T10:00:00`, a missing field |
| S2.4 | All booking SQL uses bound parameters; nothing from the request is put into SQL text | code review at the checkpoint |
| S2.5 | The 409 and 500 answers never contain database messages, constraint names or other bookings' owners | pytest asserts the exact 409 text |
| S2.6 | The page never shows a status code or stack trace; it shows the API `detail`, or "API not reachable" | Vitest |
| S2.7 | The name is kept in `sessionStorage` only (gone when the tab closes), never in a cookie or `localStorage` | Vitest |
