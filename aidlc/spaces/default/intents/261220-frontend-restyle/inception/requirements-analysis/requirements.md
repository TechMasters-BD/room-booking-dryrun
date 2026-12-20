# Requirements: Frontend restyle to the docs/ui mockups

## Intent analysis

- **Goal**: make Room Booker look like the three mockups in `docs/ui` (Book a room, Rooms, My bookings): their layout, spacing, colours, Inter font and navigation bar, on every page. [desc]
- **Type**: visual enhancement of an existing frontend (brownfield). No new behaviour.
- **Scope**: frontend only. Styles live in `frontend/src/styles.css`, with small markup additions in `.jsx` files where CSS alone cannot match the mockup. [Q3]
- **Hard boundary**: every API, rule and test stays as it is. [desc] Where the mockups and the project documents disagree, `docs/ui/README.md`'s table "Where the documents win" decides. [desc]
- **Complexity**: standard. Many selectors change but no logic does; the risk is breaking a tested text, role or structure.

## Functional requirements

### FR1 Colour palette
- **FR1.1** `styles.css` defines the mockup palette as CSS custom properties in `:root` and uses them everywhere:
  - page `#F7F7F5`, cards `#FFFFFF`, borders `#E4E4E0`;
  - text `#1A1A1A`, muted text `#5F6368`;
  - accent `#2F4AD0`, accent tint `#EEF1FC`;
  - error `#B3261E` on `#FCEEEE`, success `#1E6B3A` on `#EAF5EE`.
  
  These replace today's palette. [desc, README]
- **FR1.2** No colour value used for page text, borders, buttons or messages falls outside FR1.1, except for shades the mockup HTML itself uses (for example the input border `#D6D6D1`, label `#4A4F57`, table header `#FAFAF8`, row border `#EDEDE9`, current-link text `#1F338F`, and the alert and success border and title colours).
- Acceptance: Given any page, when it renders, then the page background is `#F7F7F5`, cards are `#FFFFFF` with a `#E4E4E0` border, and body text is `#1A1A1A`.

### FR2 Inter font
- **FR2.1** The first line of `styles.css` is an `@import` of the Google Fonts stylesheet for Inter, weights 400, 500, 600 and 700, with `display=swap`. [Q2]
- **FR2.2** The body font is `"Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`, so the system font shows when Google Fonts cannot be reached. [Q2]
- Acceptance: Given a browser that can reach Google Fonts, when a page loads, then text renders in Inter. Given one that cannot, then text renders in the system font and the page still works.

### FR3 Header and navigation bar
- **FR3.1** The header is a white bar with a bottom border, and its content sits in a centred container: max width 1200px, padding 12px 32px. [mockup]
- **FR3.2** "Room Booker" is shown bold beside a decorative calendar icon. The icon is hidden from assistive technology (`aria-hidden="true"`) and adds no text. [Q3, mockup]
- **FR3.3** The navigation links are pills. The current link (`aria-current="page"`) has the accent tint `#EEF1FC` background and `#1F338F` text at weight 600. Other links are muted text with a hover state. [mockup]
- **FR3.4** The link order is Book, Rooms, My bookings, Day, Find. The mockup shows only the first three; Day and Find stay because the tests require them. Every link keeps its name and `href` (`/book`, `/`, `/my-bookings`, `/day`, `/find`), and Rooms stays the home page `/`. [Q3, tests]
- **FR3.5** The API badge ("Checking API" / "API connected" / "API not reachable", `role="status"`) stays in the header, restyled to match. [tests, team.md Deployment smoke check]
- **FR3.6** When a name is stored, the right side of the header shows a muted "Booking as" label, then the name and the "Change" button, styled after the mockup's "Booking as" area. The name is still entered on the "Who are you?" page; no always-visible name input is added. [Q3, tests]
- Acceptance: Given the Book page, when it renders, then the "Book" pill shows the accent tint and has `aria-current="page"`, and the five links read Book, Rooms, My bookings, Day, Find in that order. Given a stored name "Ana", then the header shows "Booking as", "Ana" and a "Change" button.

### FR4 Page layout and headings
- **FR4.1** Page content sits in a centred container: max width 1200px, padding 40px 32px 56px. Stacked sections are spaced 24px apart. [mockup]
- **FR4.2** `h1` is 30px, weight 700, letter-spacing -0.02em. Each page may show a short muted subtitle (15px) under its `h1`. A subtitle adds new text and changes no tested text. [Q3, mockup]
- Acceptance: Given any page at desktop width, then the `h1` is 30px bold and the content is no wider than 1200px.

### FR5 Cards, forms and buttons
- **FR5.1** Forms and content blocks render as white cards: 1px `#E4E4E0` border, radius 12px, padding 20px. [mockup]
- **FR5.2** Text inputs, number inputs, date inputs and selects are 44px high, with radius 8px and a `#D6D6D1` border. They show a visible accent focus ring. [mockup]
- **FR5.3** Labels are 13px, weight 500, `#4A4F57`. The Start and End fieldsets keep their legends and are restyled to sit inside the card. [mockup]
- **FR5.4** Primary buttons are accent `#2F4AD0` with white text, weight 600, radius 8px. Secondary buttons ("Cancel", "No", "Change") are outlined. Disabled buttons look disabled. [mockup]
- Acceptance: Given the Book page, then the booking form is inside a white rounded card, the inputs are 44px high, and "Book" is an accent-coloured button.

### FR6 Tables
- **FR6.1** The Rooms table and the My bookings table render as white rounded (12px) cards. Header cells are 12px uppercase `#5F6368` on `#FAFAF8`. Body cells have padding 14px 20px and are separated by `#EDEDE9` row borders. [mockup]
- **FR6.2** First columns stay `<td>`. Every column and cell text stays as it is: Rooms shows Name and Capacity; My bookings shows Room, Start and End as `YYYY-MM-DD HH:MM`, plus the Actions cell. [tests]
- Acceptance: Given rooms exist, when the Rooms page renders, then the table is a rounded white card with an uppercase muted header row, and the cells read as today.

### FR7 Messages and states
- **FR7.1** Error messages (`role="alert"`) render as a box with `#FCEEEE` background, `#F2C9C6` border, `#8C1D18` text and radius 10px. Success messages (`role="status"`) render as a box with `#EAF5EE` background, `#C4E3CF` border, `#174F2B` text and radius 10px. Each may carry a CSS-only icon. [mockup]
- **FR7.2** Message texts, their roles and the existing "! " prefix span stay unchanged. This includes the 409 text "That room is already booked at that time.", which wins over the README's "<Room> is already booked <from> to <to>". [Q1, tests]
- **FR7.3** Loading and empty states ("Loading rooms...", "No rooms yet. Add the first one below.", "You have no bookings yet." with its Book link) are styled as muted text or a dashed empty-state card. Their text is unchanged. [mockup, tests]
- Acceptance: Given a booking that overlaps, when the person books, then "That room is already booked at that time." shows in a red-tinted rounded box with `role="alert"`.

### FR8 Page-specific layout
- **FR8.1 Rooms page**: the table comes before the "Add a room" form in the DOM, as today. The form is a card and the table is a card. There are no Remove buttons and no "Booked today" column. [README, tests]
- **FR8.2 Book page**: keeps the Room select and the Start and End date and time fieldsets on quarter hours, styled as a card. There is no People filter, no "Find rooms" button, no "When rooms are free" timeline and no half-hour slots; the half-hour times and the 09:00 to 12:00 booking in the mockup are not taken. [README]
- **FR8.3 My bookings page**: the table is a card. The cancel confirm ("Cancel this booking?", "Yes, cancel", "No"), the "In progress" state and the row errors are styled to match. Room + "Seats N", the separate Date and Time columns and the header "Book a room" button are not taken, because the tested cell texts stay. [tests]
- **FR8.4 Pages without a mockup** ("Who are you?", Room day, Find a room) use the same tokens, cards, inputs, buttons and messages, so every page looks like part of the same app. [desc: "navigation bar on every page"]
- Acceptance: Given the Room day page, then its form is a white card with 44px inputs and an accent "Show" button, and the "Free" and "Booked" slots stay readable as text.

### FR9 Narrow screens
- **FR9.1** At widths of 767px and below (today's breakpoint), the header wraps so the links, badge and name stay usable without horizontal page scrolling. Page padding shrinks to 16px. Tables may scroll horizontally inside their card. [code-structure.md]
- Acceptance: Given a 375px-wide window, when any page renders, then the page itself does not scroll sideways.

## Non-functional requirements

- **NFR1 Tests unchanged and green**: `make verify` (ruff, backend tests, frontend tests, frontend build) passes. No existing test file's assertions change. Tests are added only for new markup behaviour (for example, the nav order and the "Booking as" label). [team.md Testing Posture, project.md Forbidden]
- **NFR2 No API or rule change**: no file under `backend/` changes. `frontend/src/api.js`, `name.js` and `times.js` keep their behaviour. [desc]
- **NFR3 Plain CSS, plain JavaScript**: all styles are in `frontend/src/styles.css`. There are no inline `style` attributes, no CSS framework or UI kit, no CSS-in-JS, no new npm dependency and no TypeScript. [desc, project.md Mandated/Forbidden]
- **NFR4 Accessibility kept**: text and its background, and button text and its background, keep a contrast ratio of at least 4.5:1 (WCAG 2.1 AA for normal text). Every interactive element shows a visible focus outline. Colour is never the only signal (the badge keeps its words and the slots keep "Free"/"Booked"). Decorative icons are `aria-hidden`. [phase rules, current code]
- **NFR5 Graceful font fallback**: if the Inter stylesheet fails to load, pages render in the system font with no layout breakage and no console error that stops the app. [Q2]

## Constraints

- Styles only in `frontend/src/styles.css`; the frontend stays plain JavaScript with React and Vite. [project.md]
- Never change an existing test assertion. [project.md Forbidden]
- `docs/vision.md` and `docs/technical-environment.md` decide the rules over the mockups (quarter hours, two hours at most, no removing rooms, stretch goals stay where they are). [README]
- Committed locally on `main` as one squash commit; a person pushes. [team.md]

## Assumptions

- The deploy (nginx on port 8080) sends no Content-Security-Policy, so the browser may load Google Fonts. Checked in `frontend/nginx.conf`, which adds no such header. [assumption]
- Pages without a mockup (Who are you?, Room day, Find a room) should follow the same visual language rather than stay as they are. [assumption, from "on every page"]

## Out of scope

- Any API, backend, database or rule change, including the 409 message wording. [Q1]
- Remove buttons and the "Booked today" column on Rooms; People filter, "Find rooms" and the availability timeline on Book; half-hour slots. [README]
- Replacing the "Who are you?" page with an always-visible "Booking as" input. [Q3, tests]
- Merging /day or /find into the Book page.
- Self-hosting font files. [Q2]

## Open questions

None.

## Sources

- [desc] Initial description: "Restyle the frontend to match the mockups in docs/ui. Read docs/ui/README.md first: take the layout, colors, Inter font and navigation from the mockups, and follow its table of where the documents win. Keep every API, rule and test as it is. Plain CSS in frontend/src/styles.css only."
- [Q1] `requirements-analysis-questions.md` Q1: A (keep the current 409 message).
- [Q2] Q2: B (`@import` Google Fonts in `styles.css`).
- [Q3] Q3: B (`styles.css` plus small markup additions; no asserted text, role or link changes).
- [README] `docs/ui/README.md`.
- [mockup] `docs/ui/book-a-room.html`, `rooms.html`, `my-bookings.html`.
- [tests] Test locks listed in `aidlc/spaces/default/codekb/room-booking-dryrun/component-inventory.md`.

## Assumptions & Open Questions

- [assumption] No Content-Security-Policy blocks Google Fonts (checked in `frontend/nginx.conf`).
- [assumption] Pages without a mockup follow the same visual language.
