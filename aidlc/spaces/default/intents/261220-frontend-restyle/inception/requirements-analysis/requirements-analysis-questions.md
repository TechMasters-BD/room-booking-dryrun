# Requirements Analysis Questions: Frontend restyle

The request: restyle the frontend to match the mockups in `docs/ui`, taking the layout, colours, Inter font and navigation from them and following `docs/ui/README.md`'s table of where the documents win, while keeping every API, rule and test as it is, with plain CSS in `frontend/src/styles.css` only.

The scan of the code found three places where those instructions pull against each other. Everything else (colours, spacing, cards, tables, buttons, the header look) is settled by the README and the mockups and is not asked here.

## Q1. [Product manager] The "room already booked" message

`docs/ui/README.md` asks for the 409 message "<Room> is already booked <from> to <to>". Today the API sends "That room is already booked at that time." (`backend/roombooker/api.py`), and three frontend tests check that exact text (`api.test.js`, `BookPage.test.jsx`, `RoomFinder.test.jsx`). The README's table of where the documents win does not cover this, and you asked to keep every API and test as it is. Which wins?

A. Keep the current message "That room is already booked at that time." unchanged: the API and the tests stay as they are, and only its look (the red alert box) changes (recommended: it is the only option that keeps every API and test as asked)
B. Change the API message to the mockup's wording. This changes the API and the existing test assertions, which the team rules forbid
C. Leave the API alone and have the frontend show the mockup's wording in place of the API's. The three tests that check the current text would then fail, and the rules forbid changing their assertions
X. Other (please specify)

[Answer]: A

## Q2. [Developer] How the Inter font is loaded

The mockups load Inter (weights 400 to 700) from Google Fonts with a `<link>` in the page head. You asked for plain CSS in `frontend/src/styles.css` only. Today the app makes no requests outside its own server.

A. Name Inter first in the font list in `styles.css` (`font-family: "Inter", system-ui, ...`) and load nothing. Inter shows only where it is installed, and every other machine gets the system font. No new files and no outside requests
B. Add an `@import` of the Google Fonts stylesheet at the top of `styles.css`. Inter shows everywhere, but each page load fetches it from Google, and the app makes its first outside request. If that request fails, the system font is used (recommended: it matches the mockups everywhere and keeps the change inside `styles.css`)
C. Self-host the Inter font files in the frontend and load them with `@font-face` in `styles.css`. Inter shows everywhere with no outside request, but it adds font files outside `styles.css`
X. Other (please specify)

[Answer]: B

## Q3. [Designer] How far the page markup may change to match the mockups

The existing tests lock parts of the page that differ from the mockups. These stay whatever you pick:

- the Day and Find links;
- the "API connected" badge in the header;
- the "Who are you?" page and its Change button, kept in place of the mockup's always-visible "Booking as" field;
- the table cells and texts;
- the Rooms table above the "Add a room" form, because the empty text says "Add the first one below.".

Some of the mockup look can be reached with `styles.css` alone, and some needs small markup changes in the `.jsx` files. Examples:

- putting the navigation in the mockup's order (Book, Rooms, My bookings, then Day and Find);
- wrapping the header in a centred container;
- a "Booking as" label before your name;
- the calendar icon by "Room Booker";
- short grey subtitles under the page headings.

Which do you want?

A. `styles.css` only: change no `.jsx` file. The look gets as close to the mockups as CSS allows, and the links stay in today's order
B. `styles.css` for every style, plus small markup additions in the `.jsx` files where CSS alone cannot match the mockup (link order, wrapper elements, class names, a decorative icon, a "Booking as" label, subtitles). No asserted text, label, role or link changes, and every test stays green as it is (recommended: it gets closest to the mockups while keeping the APIs, rules and tests)
C. Like B, but without any new visible text: markup changes only for order, wrappers, class names and a decorative icon. No "Booking as" label and no subtitles
X. Other (please specify)

[Answer]: B
