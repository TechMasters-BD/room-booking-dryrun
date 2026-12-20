# UI mockups

Three screens for Room Booker, made as a design and exported here. They are
mockups only, not application code. Use them for the Refined Mockups stage and
as the look of the pages.

| Screen | Mockup | Picture |
|---|---|---|
| Book a room | `book-a-room.html` | `book-a-room.png` |
| Rooms | `rooms.html` | `rooms.png` |
| My bookings | `my-bookings.html` | `my-bookings.png` |

## What to take from them

- Layout, spacing and the navigation bar on every page
- Colors: page `#F7F7F5`, cards `#FFFFFF`, borders `#E4E4E0`, text `#1A1A1A`,
  muted text `#5F6368`, accent `#2F4AD0`, accent tint `#EEF1FC`,
  error `#B3261E` on `#FCEEEE`, success `#1E6B3A` on `#EAF5EE`
- Font: Inter, 400 to 700
- The "Booking as" name field, sent as the `X-User` header
- The 409 message: "<Room> is already booked <from> to <to>"
- Plain CSS in `frontend/src/styles.css`, no CSS framework

## Where the documents win

`docs/vision.md` and `docs/technical-environment.md` decide the rules. The
mockups differ from them in these places:

| Mockup shows | Build this instead |
|---|---|
| Bookings start on the half hour | Quarter hours |
| A booking from 09:00 to 12:00 | Two hours at most |
| Remove buttons on the Rooms page | No removing rooms. Out of scope |
| People filter and "Find rooms" on the Book page | Stretch goal (Find a room). Not in U2 |
| "When rooms are free" timeline on the Book page | Stretch goal (Availability). Not in U2 |
| "Booked today" column on the Rooms page | Not required |
