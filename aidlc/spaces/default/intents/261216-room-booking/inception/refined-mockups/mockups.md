# Refined Mockups — Room Booker

Sources: `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/practices-discovery/team-practices.md`, answers in `refined-mockups-questions.md`.
No rough mockups exist (workshop scope has no Ideation phase), so these are designed directly from the stories and requirements.

Mid fidelity: real labels and copy, grayscale layout. All text is plain English in the code (team practice). Times are shown as `YYYY-MM-DD HH:MM` local office time.

## Page map

```text
+-----------------------------------------------------------+
| Top bar (every page)                                      |
|  Room Booker | Rooms | Book | My bookings | Day | Find    |
|                              [API connected] Sam (Change) |
+-----------------------------------------------------------+
        |            |            |          |       |
      Rooms        Book      My bookings    Day    Find
     (US1.x)     (US2.x)      (US3.x)    (US4.1) (US4.2)
```

Text alternative: one top bar links five pages. Rooms, Book and My bookings are Must Have; Day and Find are the Should Have stretch pages and their links appear once those pages are built. The start page is Rooms.

## M0 Top bar and API badge (US5.1, FR6.6)

```text
+--------------------------------------------------------------------+
| Room Booker   Rooms  Book  My bookings  Day  Find                  |
|                               ( * API connected )  Sam  [Change]   |
+--------------------------------------------------------------------+
```

| State | Badge text | Notes |
|---|---|---|
| loading | "Checking API" | shown until `GET /api/health` answers |
| success | "API connected" | health answered 200 `{"status": "ok"}` |
| error | "API not reachable" | network failure or non-200 |

The badge shows a dot plus the text; colour is never the only signal. The current page link is marked with `aria-current="page"` and an underline.

## M1 "Who are you?" (FR6.1)

Shown in place of the page content (top bar still visible, name area empty) whenever no name is stored for this browser session.

```text
+--------------------------------------------+
|  Who are you?                              |
|                                            |
|  Your name                                 |
|  [______________________]                  |
|  Your name is shown on your bookings.      |
|                                            |
|  [ Continue ]                              |
+--------------------------------------------+
```

- Continue with a blank or spaces-only name: message under the field "Please enter your name." and focus stays in the field.
- On success the name is stored in `sessionStorage`, the top bar shows it, and the page Sam asked for appears.
- "Change" in the top bar returns to this form, prefilled with the current name.

## M2 Rooms page (US1.1, US1.2, FR6.2)

```text
+--------------------------------------------------------------+
| Rooms                                                        |
|                                                              |
|  Name           Capacity                                     |
|  Atlas          8                                            |
|  Boreal         12                                           |
|                                                              |
|  Add a room                                                  |
|  Name                      Capacity                          |
|  [______________]          [____]                            |
|  [ Add room ]                                                |
|                                                              |
|  ! A room with that name already exists.                    |
+--------------------------------------------------------------+
```

| State | What Sam sees |
|---|---|
| loading | "Loading rooms..." in place of the table |
| empty | "No rooms yet. Add the first one below." with the form |
| populated | table of rooms, sorted by name |
| success after add | new room appears in the table; message "Room Atlas added."; form cleared |
| error (422 / 409) | the API `detail` text below the form with a "!" marker; what Sam typed stays |
| error (load failed) | "Could not load rooms: <detail or 'API not reachable'>" |

Capacity input is `type="number"`, `min="1"`, `step="1"`.

## M3 Book page (US2.1, US2.2, US2.3, FR6.3, FR6.5)

```text
+--------------------------------------------------------------+
| Book a room                                                  |
|                                                              |
|  Room                                                        |
|  [ Atlas (8)            v ]                                  |
|                                                              |
|  Start date         Start time                               |
|  [2026-12-21]       [10:00 v]                                |
|                                                              |
|  End date           End time                                 |
|  [2026-12-21]       [11:00 v]                                |
|  Times are on the quarter hour. A booking can last up to     |
|  2 hours and can run past midnight.                          |
|                                                              |
|  [ Book ]                                                    |
|                                                              |
|  ! That room is already booked at that time.                |
+--------------------------------------------------------------+
```

- Room list comes from `GET /api/rooms`; each option shows name and capacity.
- Time selects offer only quarter hours (00:00, 00:15, ... 23:45), so off-quarter times cannot be picked (error prevention). The API still checks (AC2.2.1).
- End date defaults to the start date and follows it when the start date changes, until Sam edits the end date.
- End time defaults to one hour after the start time.

| State | What Sam sees |
|---|---|
| loading | "Loading rooms..." in place of the Room select; Book disabled |
| empty | "There are no rooms yet." with a link to Rooms; no form |
| submitting | Book button reads "Booking..." and is disabled |
| success | "Booked Atlas, 2026-12-21 10:00 to 11:00." with a link to My bookings; form kept for another booking |
| error 409 | "That room is already booked at that time." (from the API `detail`) |
| error 422 / 404 / 400 | the API `detail` text |

## M4 My bookings page (US3.1, US3.2, FR6.4)

```text
+--------------------------------------------------------------+
| My bookings                                                  |
|                                                              |
|  Room     Start              End                             |
|  Atlas    2026-12-21 10:00   2026-12-21 11:00   [ Cancel ]   |
|  Boreal   2026-12-21 14:00   2026-12-21 15:30   [ Cancel ]   |
|                                                              |
|  Row after pressing Cancel:                                  |
|  Atlas    2026-12-21 10:00   2026-12-21 11:00                |
|           Cancel this booking?  [ Yes, cancel ]  [ No ]      |
+--------------------------------------------------------------+
```

| State | What Sam sees |
|---|---|
| loading | "Loading your bookings..." |
| empty | "You have no bookings yet." with a link to Book |
| populated | Sam's bookings, earliest start first |
| confirming | the row shows "Cancel this booking?" with "Yes, cancel" and "No" |
| success | row removed; message "Booking cancelled." |
| error (403 / 404 / 400) | the API `detail` text next to the row; the row stays |

## M5 Day view (US4.1, FR7.1) — Should Have

```text
+--------------------------------------------------------------+
| Room day                                                     |
|  Room [ Atlas v ]   Date [2026-12-21]   [ Show ]             |
|                                                              |
|  00:00 - 10:00   Free                                        |
|  10:00 - 11:00   Booked                                      |
|  11:00 - 24:00   Free                                        |
+--------------------------------------------------------------+
```

- A plain list of slots, each labelled "Free" or "Booked" in words (no colour-only timeline).
- A booking that starts the day before is shown from 00:00 (AC4.1.3).
- States: loading "Loading the day...", whole day free "Free all day (00:00 - 24:00)", error shows the API `detail`.

## M6 Find a room (US4.2, FR7.2) — Should Have

```text
+--------------------------------------------------------------+
| Find a room                                                  |
|  People  [ 8 ]                                               |
|  Start date [2026-12-21]  Start time [10:00 v]               |
|  End date   [2026-12-21]  End time   [11:00 v]               |
|  [ Find ]                                                    |
|                                                              |
|  Atlas    10 seats   [ Book this room ]                      |
+--------------------------------------------------------------+
```

- Same date and time controls as the Book page.
- "Book this room" books it straight away with the same times, using the Book flow's messages.
- States: searching "Finding rooms...", no result "No room is free for 8 people at that time.", error shows the API `detail`.

## Coverage of stories

| Story | Mockup |
|---|---|
| US1.1, US1.2 | M2 |
| US2.1, US2.2, US2.3 | M3 (plus M1 for the name) |
| US3.1, US3.2 | M4 |
| US4.1 | M5 |
| US4.2 | M6 |
| US5.1 | M0 |
