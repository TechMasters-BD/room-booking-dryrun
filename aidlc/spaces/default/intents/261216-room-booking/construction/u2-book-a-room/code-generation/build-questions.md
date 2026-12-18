# Build Questions — U2 `u2-book-a-room` Code Generation

The build stopped at plan Step 7. Two existing U1 tests conflict with the approved plan, and existing assertions change only when you ask.

## Question 1
U1 tests `test_migrate_creates_schema_version_rooms_and_bookings` and `test_migrate_twice_keeps_data` (`backend/tests/test_db.py`) assert the stored schema version is exactly `1`. Adding U2's schema step 2 (the no-overlap guard) makes a fresh database version 2, so those two assertions must change for the guard to exist at all.

A) Change both to expect the build's latest version (`len(db.STEPS)`), so they keep passing as later units add steps (Recommended)
B) Change both to expect exactly `2`
X) Other (please specify)

[Answer]: A

## Question 2
Mockup M1 says the "Who are you?" form shows whenever no name is stored, but U1's test renders the app with no name and expects the Rooms page. When should the name form appear?

A) Only before booking: on the Book page (and later My bookings) when no name is stored, and when Change is pressed; the Rooms page works without a name, and no U1 test changes (Recommended)
B) On every page whenever no name is stored, as M1 says; U1's Rooms-page app test changes to enter a name first
X) Other (please specify)

[Answer]: A
