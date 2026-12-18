# Functional Design Questions — U4 `u4-availability`

Sources: `unit-of-work.md` (U4), `unit-of-work-story-map.md` (US4.1, US4.2), `stories.md` (AC4.1.1–AC4.1.4, AC4.2.1–AC4.2.3), `requirements.md` (FR7.1, FR7.2, FR2.2–FR2.4, FR4.1, NFR2, NFR3), `components.md` (Availability), `contract-summary.md` (C1 `/api/rooms/available`, `/api/rooms/{room_id}/day`, Slot), `mockups.md` (M5, M6) and `interaction-spec.md` (DaySlots and RoomFinder).

Already settled, so not asked: the finder refuses with 422 any time that breaks a booking rule, including a start in the past (AC4.2.3 points to US2.2, which includes AC2.2.4); slots carry only start, end and free or booked, never who booked (contract `Slot`); rooms are listed by name (contract); the day runs 00:00 to the next day 00:00 and bookings are clipped to it (AC4.1.3).

## Question 1
When two bookings of a room touch (10:00–11:00 and 11:00–12:00), how should the day view show them?

A) As two separate "Booked" rows, one per booking; free rows only fill the gaps between bookings (Recommended)

B) Merged into one "Booked" row, 10:00–12:00

X) Other (please specify)

[Answer]: A

## Question 2
What does "Book this room" on the Find a room page do?

A) Books that room straight away with the times searched, and shows the Book flow's messages (success, or "That room is already booked at that time." if someone got there first), as mockup M6 says (Recommended)

B) Opens the Book page with the room and times filled in; Sam presses Book there

X) Other (please specify)

[Answer]: A

## Question 3
Which of the two new pages ask for the person's name first ("Who are you?")?

A) Find a room asks first, like Book and My bookings, because it can book; the Day view is read-only and opens without a name, like Rooms (Recommended)

B) Both pages ask for the name first

C) Neither asks first; Find a room asks only when "Book this room" is pressed

X) Other (please specify)

[Answer]: A
