# User Stories Assessment

- **Decision**: Execute
- **Rationale**: Room Booker is a new, user-facing web app. Staff create rooms, book them, see their bookings, cancel, and (stretch) look up free times and fitting rooms. Each journey has business rules (quarter-hour times, at most 2 hours, no past starts, no double booking) whose acceptance criteria drive the team's test-first work.
- **Factors considered**:
  - Project type: greenfield, workshop scope, Minimal depth
  - User-facing scope: four pages plus a health badge (FR6), and the API behind them (FR1–FR5, FR7)
  - Complexity signals: concurrency (NFR1), validation rules (FR2.2–FR2.4), ownership on cancel (FR3.2)
  - One user type (office staff), identified only by the name they type (`X-User`)
- **Where stories add the most value**:
  - Turning each booking rule into Given/When/Then criteria the team can write tests from first
  - Making the walking skeleton (U1: health badge, rooms API, Rooms page) and the later units separable by story
  - Keeping the two stretch goals as their own, lower-priority stories
