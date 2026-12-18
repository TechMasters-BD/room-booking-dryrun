# Code Generation Plan — U4 `u4-availability` (Availability, stretch)

## Summary

- Builds: `GET /api/rooms/{room_id}/day?date=` (the room's booked and free slots for one day, bookings clipped to 00:00–24:00, each booking its own row), `GET /api/rooms/available?people=&start=&end=` (rooms with enough seats and no overlapping booking, by name), the Day view page (no name needed) and the Find a room page (name first; "Book this room" books straight away), plus "Day" and "Find" in the top bar
- Touches: `backend/roombooker/` (`availability.py` new; `bookings.py`, `db.py`, `api.py` changed), `backend/tests/` (`test_availability.py`, `test_availability_db.py`, `test_availability_api.py` new), `backend/scripts/pg_overlap_check.py` (two new checks), `frontend/src/` (`times.js` new, shared by the Book and Find pages; `api.js`, `App.jsx`, `components/TopBar.jsx`, `components/BookingForm.jsx`, `styles.css` changed; `pages/DayPage.jsx`, `pages/FindPage.jsx`, `components/DaySlots.jsx`, `components/RoomFinder.jsx` and their tests new; `api.test.js` gains tests)
- Tests: about 40 written first: about 28 pytest (slot building, input checks, both queries, routes, injection, log line) and about 12 Vitest + Testing Library (API calls, both pages, top bar links)
- No schema change, no new dependency, no change to Compose, nginx, Dockerfiles or the CI workflow; no existing assertion changes

Sources: `functional-spec.md`, `rules.md`, `entities.md` (U4 Functional Design) and its review (answers Q1 = A separate rows, Q2 = A book straight away, Q3 = A only Find asks for the name); the six U4 NFR Requirements files and review; the six U4 NFR Design files (`performance-design.md` P1–P3, `security-design.md` D1–D6, `reliability-design.md` R1–R7, `scalability-design.md`, `observability-design.md`, `logical-components.md`) and review; `infrastructure-specification.md`, `monitoring-design.md`, `cicd-pipeline.md` (U4 Infrastructure Design) and review; `contract-summary.md`; `unit-of-work.md`; `requirements.md`; mockups M0, M5, M6 and `interaction-spec.md`; U1–U3 and U5 code as built; the Testing Contract (TDD, Minimal strategy, workshop scope).

Methodology: TDD. For every behaviour, write a failing test and run it first. Then write the least code that passes, then tidy up while the tests stay green. No existing assertion is changed.

## Steps

### Step 1 — Test runners ready
- [x] Run both commands from `unit-test-instructions.md` before any U4 test exists. Record that both runners start and that the U4 files are not found. The rest of the suite is green (160 pytest, 55 Vitest).

### Step 2 — Slot building and input checks (pure): Red
- [x] `backend/tests/test_availability.py`, failing first:
  1. `day_slots`: one booking 10:00–11:00 → free 00:00–10:00, booked 10:00–11:00, free 11:00–next 00:00 (AC4.1.1); no bookings → one free slot for the whole day (AC4.1.2); 23:00 the day before → 00:30 → booked 00:00–00:30, then free (AC4.1.3)
  2. touching bookings 10–11 and 11–12 stay two booked rows with no free row between (Q1 = A); a booking ending at 00:00 of the day is not in it; a booking 23:00 → 00:30 of the next day is clipped to 24:00
  3. 96 quarter-hour bookings fill the day: 96 booked rows, no free row (NFR5.12)
  4. every slot time is `YYYY-MM-DDTHH:MM:SS`; the last slot ends at the next day `00:00:00`
  5. `day_window("2026-12-21")` → day start and end; `"2026-02-30"`, `"2026-12-1"`, `"٢٠٢٦-12-21"`, `"9999-12-31"`, `""`, `None` → refusal with "Date must be like 2026-12-21."; DST dates 2027-03-28 and 2027-10-31 give 24-hour days (NFR3.7)
  6. `whole_number`: `"8"` → 8; `"2147483647"` → value; `"0"`, `"2147483648"`, `"+5"`, `" 5"`, `"5_0"`, `"٥"`, `"abc"`, `""`, `None`, `"12345678901"` → `None`
  7. `bookings.parse_date_time` is public and behaves as before (the U2 tests stay as they are)
- [x] Run; record the failing output

### Step 3 — Pure parts: Green and Refactor
- [x] `backend/roombooker/availability.py`: `DAY_FORMAT` message, `day_window`, `whole_number`, `day_slots` (input: `(start, end)` `datetime` pairs in start order)
- [x] `bookings.py`: rename `_parse_date_time` to `parse_date_time`; `read_booking` uses it. It keeps U2's `strptime` forms, so the finder accepts exactly what booking accepts.
- [x] Run; green; tidy

### Step 4 — The two reads: Red
- [x] `backend/tests/test_availability_db.py`, a fresh SQLite file each:
  8. `day_bookings(room_id, day_start, day_end)`: unknown room → `None`; a room with no bookings that day → `[]`; bookings in the day, in start order, as `datetime` pairs; a booking only touching the day is left out
  9. `free_rooms(people, start, end)`: Atlas (10, free), Cove (6, free), Boreal (12, booked 10:00–11:00) → only Atlas for 8 people at 10:00–11:00 (AC4.2.1); Boreal booked 09:00–10:00 only touches, so it is listed; the order is name ignoring case, then id; nothing fits → `[]`
  10. each call runs exactly one SQL statement (a wrapped connection counts them) (NFR1.16)
  11. neither result carries a user name (S4.2)
- [x] Run; record the failing output

### Step 5 — The two reads: Green and Refactor
- [x] `db.py`: `SELECT_DAY_BOOKINGS` (rooms LEFT JOIN bookings with the time filter in `ON`, `WHERE r.id = ?`, `ORDER BY b.start_at, b.id`), `SELECT_FREE_ROOMS` (`capacity >= ?` and `NOT EXISTS` an overlapping booking, `ORDER BY name_key, id`). Both run on `connect()`, never `write()`. Times are bound with `_time_value`; SQLite text is turned into `datetime`.
- [x] Run; green; ruff clean; tidy

### Step 6 — Routes: Red
- [x] `backend/tests/test_availability_api.py` with U2's replaceable `api.now` fixed at 2026-12-21 09:05:
  12. `GET /api/rooms/1/day?date=2026-12-21` → 200 slots (AC4.1.1); no `X-User` needed (S4.6)
  13. `/api/rooms/999/day?date=2026-12-21` → 404 "Room not found." (AC4.1.4); `/api/rooms/abc/day`, `/0/day`, `/99999999999/day` → 404 JSON, never 422
  14. missing or bad `date` → 422 "Date must be like 2026-12-21."; `date=2026-12-21' OR '1'='1` → 422 and the tables are unchanged (S4.1)
  15. `GET /api/rooms/available?people=8&start=2026-12-21T10:00:00&end=2026-12-21T11:00:00` → `[Atlas]` (AC4.2.1); none → `[]`
  16. `people=0`, `people=abc` or missing → 422 "People must be a whole number of at least 1." (AC4.2.3)
  17. 10:10, over 2 hours, end before start, start in the past (09:00 when now is 09:05), and missing start or end → 422 with the U2 message, in U2 order (AC4.2.3, BR10.2)
  18. the request log line for a U4 call carries no `X-User` name (O4.2)
- [x] Run; record the failing output

### Step 7 — Routes: Green and Refactor
- [x] `api.py`: `GET /api/rooms/available`, declared before the day route; then `GET /api/rooms/{room_id}/day`. Every parameter is optional text, so no FastAPI 422 appears. The check order follows `rules.md`, and errors are JSON `detail`.
- [x] Run; green; tidy

### Step 8 — PostgreSQL checks
- [x] `backend/scripts/pg_overlap_check.py`: add a day-view clipping check (a booking 23:00 → 00:30 seen from the next day as booked 00:00–00:30 in API time form) and a finder check (a booking that only touches the search time still lists the room). Clean up, and update the PASS line.
- [x] Check: `python -m py_compile` and ruff are clean. The script still refuses to run without a `postgresql://` `DATABASE_URL`. There is no PostgreSQL here, so CI's `postgres` job is its first run.

### Step 9 — Frontend API calls and shared times: Red, then Green
- [x] `frontend/src/api.test.js` (new tests only):
  - `getDay(3, "2026-12-21")` sends `GET /api/rooms/3/day?date=2026-12-21`.
  - `findRooms(8, start, end)` sends `GET /api/rooms/available?people=8&start=…&end=…` with the values URL-encoded.
  - A 422 rejects with the API `detail`.
- [x] `frontend/src/times.test.js`: `bookedMessage`, `shownTime` and `nextQuarterHour` behave as BookingForm does today.
- [x] Run; record Red.
- [x] Add `getDay` and `findRooms` to `api.js`. Move BookingForm's time helpers into `times.js` and import them in `BookingForm.jsx`, with no behaviour change; the existing BookPage tests stay as they are.
- [x] Run; green.

### Step 10 — Pages: Red
- [x] `pages/DayPage.test.jsx`, `components/DaySlots.test.jsx`, `pages/FindPage.test.jsx` and `components/RoomFinder.test.jsx` (fetch mocked, fixed `Date`):
  19. Day view opens with no stored name and shows no name form (Q3 = A). Room select from the room list; the date defaults to today. Show displays "Loading the day..." first, then rows like "10:00 - 11:00 Booked", with the day end written "24:00".
  20. A single free slot shows "Free all day (00:00 - 24:00)". No rooms shows "No rooms yet." with a link to Rooms. A failed room list or day shows the API `detail` or "API not reachable".
  21. Find a room with no stored name shows the name form first (Q3 = A).
  22. Find displays "Finding rooms..." first, then rows like "Atlas 10 seats Book this room". An empty result shows "No room is free for 8 people at that time." (AC4.2.2). A 422 shows its `detail`.
  23. "Book this room" sends the booking with `X-User`, the room and the searched times; the button reads "Booking..." while it runs.
      - 201: "Booked Atlas, 2026-12-21 10:00 to 11:00." with a link to My bookings, and the row is removed.
      - 409: "That room is already booked at that time." and the row is removed.
      - Any other error: the `detail` is shown and the row stays.
  24. Changing a search field clears the results and messages.
  25. The top bar shows "Day" and "Find", with `aria-current` on the current page.
- [x] Run; record the failing output.

### Step 11 — Pages: Green and Refactor
- [x] Build `DayPage.jsx`, `DaySlots.jsx`, `FindPage.jsx` and `RoomFinder.jsx`.
- [x] `App.jsx` adds the `/day` and `/find` pages, with `NameGate` only for Find. `TopBar.jsx` adds the two links.
- [x] Styles go in `styles.css`. All text is plain English.
- [x] Run; green; tidy.

### Step 12 — Whole check and timing
- [x] `make verify` passes
- [x] Hand timing (NFR1.14, NFR1.15) by U2's method: a scratch SQLite file with 50 rooms and 5,000 bookings, uvicorn, and 400 httpx calls of each U4 route. p95 must be under 200 ms. Delete the scratch files afterwards.
- [x] `git status`: only the files in the Summary changed or were added; none of the person's files changed

### Step 13 — Records
- [x] Write `code-summary.md`, `traceability.json` and `source-manifest.json`. The summary includes the contract notes: the day route reads `room_id` as text (a bad id gives 404, not 422); the finder is declared before the day route.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "tdd",
  "source": "team",
  "ordering": "For each behaviour, write a failing test before the code that makes it pass, then run it.",
  "scope": "workshop",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "We write tests first for every behaviour, as part of every piece of work, never\nas a later clean-up.\n\n- **Methodology**: tdd\n- **Ordering**: For each behaviour, write a failing test before the code that makes it pass, then run it.\n- **Methodology evidence**: the team chose tests first in the interview (Q3, answer A), matching `docs/technical-environment.md` § Rules (\"Write the test first for every behaviour\").\n- **Coverage**: no coverage minimum for this workshop app; the existing suite stays green.\n- **Assertions are fixed**: never change an existing assertion to make a test pass (also a hard rule in `discovered-rules.md`).\n- **Tools**: pytest (with httpx) for the backend; Vitest and Testing Library for the frontend.\n- **One check for everything**: `make verify` (ruff, backend tests, frontend tests, frontend build) must pass before work lands on `main`.\n- **Booking rule**: the no-overlap rule is tested against the database itself (two overlapping inserts, the second refused), not only a Python pre-check."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "tdd",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - Red: write the failing tests and record the failing command output.",
      "Data model / database behavior - Green: implement only enough behavior to pass.",
      "Data model / database behavior - Refactor: improve the implementation while tests stay green.",
      "Repository / data access - Red: write the failing tests and record the failing command output.",
      "Repository / data access - Green: implement only enough behavior to pass.",
      "Repository / data access - Refactor: improve the implementation while tests stay green.",
      "Business logic - Red: write the failing tests and record the failing command output.",
      "Business logic - Green: implement only enough behavior to pass.",
      "Business logic - Refactor: improve the implementation while tests stay green.",
      "API / endpoint - Red: write the failing tests and record the failing command output.",
      "API / endpoint - Green: implement only enough behavior to pass.",
      "API / endpoint - Refactor: improve the implementation while tests stay green.",
      "Frontend behavior - Red: write the failing tests and record the failing command output.",
      "Frontend behavior - Green: implement only enough behavior to pass.",
      "Frontend behavior - Refactor: improve the implementation while tests stay green.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:38aaf09ea87976d9d9cc29f9c75c50028d807a87716486b218d83f464c02a9bf",
  "contract_sha256": "sha256:2c8594cc4857bd4b6e8daeddacde358a06f261a6ad9e1849dce21ca842341215"
}
```
