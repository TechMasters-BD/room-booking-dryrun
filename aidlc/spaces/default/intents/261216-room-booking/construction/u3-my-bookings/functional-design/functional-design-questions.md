# Functional Design Questions — U3 `u3-my-bookings`

Unit: `GET /api/bookings/mine`, `DELETE /api/bookings/{id}`, and the My bookings page with the inline "Cancel this booking?" confirm.

## Question 1
Can a booking be cancelled after it has started? (open question C1 from Contract Design)

A) Only bookings that have not started yet can be cancelled; a booking that has started or ended answers 409 "This booking has already started." and stays; the page shows no Cancel button on it (Recommended)
B) Any of your own bookings can be cancelled at any time, past ones included
X) Other (please specify)

[Answer]: A

## Question 2
Which of my bookings does My bookings list?

A) Only bookings that have not ended yet (in progress and upcoming), earliest first; finished ones drop off (Recommended)
B) All my bookings, past ones included, earliest first
X) Other (please specify)

[Answer]: A

## Question 3
How is "my" booking matched to the name in `X-User`?

A) Exactly, after trimming spaces, as U2 stores it: "Sam" and "sam" are different people (Recommended)
B) Ignoring upper and lower case: "Sam" and "sam" are the same person
X) Other (please specify)

[Answer]: A
