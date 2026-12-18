# Refined Mockups — Questions

No rough mockups exist (workshop scope skips Ideation), so the mockups are designed directly from `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md` and `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`. Constraints already fixed: plain JavaScript React, plain CSS in `frontend/src/styles.css`, no CSS framework or UI kit, plain English text.

## Q1. [Designer] How Sam moves between pages
Four core pages (Rooms, Book, My bookings) plus two stretch pages (Day view, Find a room), and the "API connected" badge on every page.

A. One top bar on every page: app name, links to each page, the API badge and Sam's name with a "Change" link
B. A single page with tabs that switch the section shown
X. Other (please specify)

[Answer]: A

## Q2. [Designer] How Sam gives their name (FR6.1)
The name is sent as `X-User` on every call and kept for the session.

A. A small "Who are you?" form shown in place of the page until a name is entered; the name is kept in the browser's session storage and can be changed from the top bar
B. A name field in the top bar that must be filled before any action button works
X. Other (please specify)

[Answer]: A

## Q3. [Designer] Cancelling a booking
Cancelling deletes the booking (requirements assumption).

A. Ask "Cancel this booking?" with Yes / No inline in the row before deleting
B. Cancel straight away and show a confirmation message
X. Other (please specify)

[Answer]: A

## Q4. [Designer] Screen sizes and accessibility level
The persona uses a desktop browser; mobile apps are out of scope.

A. Desktop first, readable down to 360 px wide (single column), WCAG 2.1 AA
B. Desktop only, WCAG 2.1 AA
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- One top bar on every page: app name, links to Rooms, Book, My bookings (and the two stretch pages), the API badge, and Sam's name with a "Change" link
- A "Who are you?" form replaces the page until Sam enters a name; the name is kept in session storage and can be changed from the top bar
- Cancelling asks "Cancel this booking?" with Yes / No inline in the row before deleting
- Desktop first, readable down to 360 px wide in a single column, WCAG 2.1 AA
- Every screen gets its loading, empty, error and success states; the Book form takes a start date-time and an end date-time so a booking can cross midnight

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
