# Code Generation Plan — U2 `u2-book-a-room` (Book a room)

## Summary

- Builds: booking a room — `POST /api/bookings` with the X-User check and time rules, the database-enforced no-overlap guard (schema step 2 on SQLite and PostgreSQL), the "Who are you?" name gate with the name in the top bar, and the Book page
- Touches: `backend/roombooker/` (`bookings.py` new; `db.py`, `api.py` changed), `backend/tests/` (`test_bookings.py`, `test_booking_db.py`, `test_booking_api.py` new; `test_db.py` one test changed as you asked), `backend/scripts/pg_overlap_check.py` new, `frontend/src/` (`name.js`, `NameGate.jsx`, `BookingForm.jsx`, `BookPage.jsx` and their tests new; `api.js`, `TopBar.jsx`, `App.jsx`, `styles.css` changed)
- Tests: about 40 written first — about 30 pytest (time rules, overlap guard and schema step 2 on SQLite, concurrency, booking API) and about 10 Vitest + Testing Library (name store, X-User header, name gate, Book page)

Sources: `functional-spec.md`, `rules.md`, `entities.md` (U2 Functional Design); the six U2 NFR Requirements files; the six U2 NFR Design files (`reliability-design.md`, `security-design.md`, `performance-design.md`, `scalability-design.md`, `observability-design.md`, `logical-components.md`); `infrastructure-specification.md` and `cicd-pipeline.md` (U2 Infrastructure Design); `contract-summary.md` (C1 `POST /api/bookings`, C2 guard owner); `unit-of-work.md`; `requirements.md`; `mockups.md` (M0, M1, M3) and `interaction-spec.md`; the U1 code as built; the reviews of the four U2 design stages; `rollback-questions.md` (Q1 = A); the Testing Contract (TDD, Minimal strategy, workshop scope).

Methodology: TDD. For every behaviour a failing test is written and run first, then the least code that passes, then a tidy-up while green. Existing assertions are never changed to make a test pass; the one exception is Step 2, which you asked for in `rollback-questions.md` (Q1 = A).

## Steps

### Step 1 — Test runners ready
- [x] Run both commands from `unit-test-instructions.md` before any U2 test exists; record that both runners start (U1's suite still green, U2 files not found yet)
- Stories: all U2

### Step 2 — Older build on a newer schema: Red (your rollback choice)
- [x] In `backend/tests/test_db.py`, change test 3 `test_migrate_refuses_a_newer_stored_version` as you asked (rollback Q1 = A): rename it `test_migrate_runs_on_a_newer_stored_version_with_a_warning`; it stores version 99, runs `migrate()`, and expects no error, the stored version still 99, and one warning log line containing "newer than this build"
- [x] Run; record the failing output
- Stories: none (team Deployment rollback rule; three design reviews)

### Step 3 — Older build on a newer schema: Green and Refactor
- [x] `db.migrate()`: when the stored version is above the build's last step, log the warning and return without running steps or changing the version; `SchemaVersionError` is no longer raised for this case (kept only if still used elsewhere, otherwise removed)
- [x] Run; green; tidy

### Step 4 — Booking rules (pure): Red
- [x] `backend/tests/test_bookings.py`, failing first, with a fixed clock of 2026-12-21 14:05:
  1. `caller_name`: missing, blank, spaces only → "Your name is required."; 101 characters → "Your name must be at most 100 characters."; `"  Sam  "` → `"Sam"`; 100 characters accepted (BR4.1, BR4.2, S2.1)
  2. `clean_booking` body shape: a list → "Request body must be a JSON object."; missing or string or `true` `room_id` → "Room must be chosen."; missing `start`, `"2026-02-30T10:00:00"`, `"tomorrow"` → the date-time message (BR4.3, S2.3)
  3. `10:00` and `10:00:00` input both come back as `2026-12-22T10:00:00` (NFR3.3)
  4. 10:10 refused, 10:15 accepted; 10:15:30 refused (BR4.5, AC2.2.1)
  5. end equal to and before start refused (BR4.6, AC2.2.3)
  6. 10:00–12:00 accepted, 10:00–12:15 refused (BR4.7, AC2.2.2)
  7. today 14:00 refused, 14:15 accepted (BR4.8, AC2.2.4)
  8. Sunday 06:00–07:00 accepted; 23:00–00:30 next day accepted (BR4.9, AC2.1.4, AC2.1.5)
- [x] Run; record the failing output
- Stories: US2.1, US2.2

### Step 5 — Booking rules: Green and Refactor
- [x] `backend/roombooker/bookings.py`: `CallerNameError`, `BookingInputError`, `caller_name(value)`, `clean_booking(body, now)` checking in the `rules.md` order; `now` passed in; times parsed with `datetime.strptime` (`%Y-%m-%dT%H:%M:%S`, `%Y-%m-%dT%H:%M`) and returned as `datetime` values
- [x] Run; green; tidy (messages as module constants)
- Stories: US2.1, US2.2

### Step 6 — Overlap guard and schema step 2 (SQLite): Red
- [x] `backend/tests/test_booking_db.py`, failing first, each on a fresh SQLite file:
  9. a fresh start ends at version 2; index `bookings_room_start` and triggers `bookings_no_overlap_insert` / `bookings_no_overlap_update` exist (NFR5.6, NFR1.2)
  10. a version-1 file (step 1 only, with one booking) upgrades to version 2 and keeps the booking; a second start is harmless (NFR5.6)
  11. a version-1 file holding two overlapping bookings of one room: start fails with "bookings already overlap", version stays 1 (NFR5.7)
  12. direct overlapping insert refused (`IntegrityError`, message `booking overlaps`) (AC2.3.5, NFR1.6)
  13. touching insert (11:00–12:00 after 10:00–11:00) and same slot in another room accepted (AC2.3.2, AC2.3.3)
  14. direct update moving a booking onto another's slot refused; updating a booking without moving it onto another accepted (NFR1.6)
- [x] Run; record the failing output
- Data-model elements named here (all asked for upstream): index `bookings_room_start (room_id, start_at)` (NFR1.2, `performance-design.md`); triggers `bookings_no_overlap_insert` and `bookings_no_overlap_update` (BR4.11, C2: U2 owns the guard, Functional Design Q1 = A); on PostgreSQL extension `btree_gist` and constraint `bookings_no_overlap` (same sources). No table or column is added.
- Stories: US2.3

### Step 7 — Overlap guard: Green and Refactor
- [x] `db.py`: a step's list may hold a function (called with the connection) as well as SQL text; step 2 per engine as written in `reliability-design.md` — SQLite: overlap pre-check raising `SchemaStepError("Step 2: bookings already overlap; fix them before upgrading.")`, `CREATE INDEX bookings_room_start`, the two `BEFORE` triggers with `SELECT RAISE(ABORT, 'booking overlaps')` using `start_at < NEW.end_at AND NEW.start_at < end_at` (the update trigger also `id <> NEW.id`); PostgreSQL: `CREATE EXTENSION IF NOT EXISTS btree_gist` and `ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)`; `migrate()` logs "schema upgraded to version 2" when it ran a step
- [x] Run; green; tidy

### Step 8 — Booking data access: Red
- [x] Add to `backend/tests/test_booking_db.py`, failing first:
  15. `create_booking(room_id, user_name, start, end)` returns id, room_id, room_name, user, start, end with times as `YYYY-MM-DDTHH:MM:SS` (BR4.12)
  16. unknown room raises `RoomNotFound` (BR4.4, AC2.1.3)
  17. an overlapping booking raises `BookingOverlap`, and only that refusal does: an end-before-start insert (the U1 check constraint) raises the database error unchanged, not `BookingOverlap` (BR4.10, S2.5)
  18. two threads calling `create_booking` for overlapping slots at the same moment (released by a `threading.Barrier`), 20 rounds: each round exactly one succeeds, the other raises `BookingOverlap`, never "database is locked" (NFR1.4, NFR1.7, AC2.3.4)
- [x] Run; record the failing output
- Stories: US2.1, US2.3

### Step 9 — Booking data access: Green and Refactor
- [x] `db.py`: `write()` transaction helper using `BEGIN IMMEDIATE` on SQLite; `create_booking()` doing the room lookup and the insert (`RETURNING id`) in one `write()` transaction; `RoomNotFound`, `BookingOverlap`, `_is_overlap(error)` (PostgreSQL sqlstate `23P01`; SQLite `IntegrityError` with message `booking overlaps`); datetimes as parameters on PostgreSQL, fixed-width text on SQLite; read-back formatted the same on both
- [x] Run; green; tidy

### Step 10 — Booking API: Red
- [x] `backend/tests/test_booking_api.py`, failing first, with the clock fixed through a module-level `now` function the test replaces:
  19. valid booking → 201 with `id`, `room_id`, `room_name`, `user` "Sam", `start`, `end` (AC2.1.1, BR4.12)
  20. no `X-User`, blank, 101 characters → 400 with the exact `detail` (AC2.1.2, BR4.1, BR4.2)
  21. room 999 → 404 "Room not found." (AC2.1.3)
  22. a list body and a bad date → 422 with the exact `detail` (BR4.3)
  23. 10:10 start, end before start, 2h15m, past start → 422 with the exact `detail` each (AC2.2.1–AC2.2.4)
  24. overlap → 409 "That room is already booked at that time."; touching → 201; other room → 201 (AC2.3.1–AC2.3.3)
  25. check order: no `X-User` with a bad body → 400; bad body with unknown room → 422; unknown room with off-quarter time → 404 (rules.md order)
  26. two threads posting overlapping bookings through the test client, 20 rounds: one 201 and one 409 each round, never 500 (NFR1.4, AC2.3.4)
  27. the request log line for a 409 has no name and no body (O2.1, O2.2)
- [x] Run; record the failing output
- Stories: US2.1, US2.2, US2.3

### Step 11 — Booking API: Green and Refactor
- [x] `api.py`: `POST /api/bookings` reads `X-User` (`Header(default=None)`), then the raw JSON body with U1's `_read_json_object`, calls `bookings.caller_name` and `bookings.clean_booking(body, now())`, then `db.create_booking` in the thread pool; handlers or `try` blocks map `CallerNameError` → 400, `BookingInputError` → 422, `RoomNotFound` → 404, `BookingOverlap` → 409; anything else stays U1's 500
- [x] Run; green; tidy

### Step 12 — PostgreSQL hand check script
- [x] `backend/scripts/pg_overlap_check.py`: refuses to run unless `DATABASE_URL` is a `postgresql://` URL; runs `db.migrate()`, creates a room "pg-check-<time>" through `db`, checks a direct overlapping insert through `db` is refused, runs the 20-round two-thread `db.create_booking` check, deletes nothing it did not create, and prints PASS or FAIL with the failing check. Uses only `db.py`. Not run in `make verify` (NFR Requirements Q1 = A); run by hand in U5.
- [x] `python -m py_compile` and ruff pass on it
- Stories: US2.3

### Step 13 — Frontend name and API header: Red
- [x] `frontend/src/name.test.js` and additions to `frontend/src/api.test.js`, failing first:
  28. `saveName("  Sam ")` stores "Sam" in `sessionStorage` under `roombooker.name`; `loadName()` returns it; nothing in `localStorage` (BR5.1, S2.7)
  29. every `getJson` / `postJson` call sends `X-User: Sam` when a name is stored (BR5.2)
  30. `createBooking(body)` posts to `/api/bookings` and returns the booking; a 409 throws with the API `detail` (AC2.3.1)
- [x] Run; record the failing output
- Stories: US2.1, US2.3

### Step 14 — Frontend name and API header: Green and Refactor
- [x] `frontend/src/name.js`; `api.js` adds the header and `createBooking`
- [x] Run; green; tidy

### Step 15 — Name gate, top bar and Book page: Red
- [x] `frontend/src/components/NameGate.test.jsx` and `frontend/src/pages/BookPage.test.jsx`, failing first:
  31. NameGate: Continue with spaces → "Please enter your name."; 101 characters → "Your name must be at most 100 characters."; "Sam" → `onSave("Sam")` (BR5.1)
  32. App with no stored name shows "Who are you?"; after Continue the top bar shows "Sam" and a Change link; Change shows the form prefilled (M1)
  33. Book page: shows "Loading rooms..." then the room select with "Atlas (8)"; time selects offer only quarter hours; end date follows the start date until edited; end time defaults to one hour after the start (M3, BR5.3)
  34. Book success shows "Booked Atlas, 2026-12-21 10:00 to 11:00." and a link to My bookings; the button reads "Booking..." while sending (AC2.1.1, BR5.3)
  35. a 409 shows "That room is already booked at that time." in the alert region; no rooms shows "There are no rooms yet." with a link to Rooms (AC2.3.1, BR5.3)
- [x] Run; record the failing output
- Stories: US2.1, US2.2, US2.3

### Step 16 — Name gate, top bar and Book page: Green and Refactor
- [x] `frontend/src/components/NameGate.jsx`, `frontend/src/components/BookingForm.jsx`, `frontend/src/pages/BookPage.jsx`; `TopBar.jsx` gets the Book link, the name and the Change link; `App.jsx` holds the name (via `name.js`), shows NameGate when there is none, and switches between Rooms and Book; styles in `frontend/src/styles.css` only; all text plain English
- [x] Run; green; tidy

### Step 17 — Whole check and hand timing
- [x] `make verify` passes (ruff, all backend tests, all frontend tests, vite build)
- [x] Time `POST /api/bookings` by hand with httpx on a scratch SQLite file seeded with 50 rooms and 5,000 bookings: 95th percentile under 200 ms (NFR1.1); delete the scratch file
- Stories: all U2

### Step 18 — Records
- [x] `code-summary.md` (what was built, decisions, the rollback change, U5 hand-off: `TZ`, `btree_gist` rights, run `backend/scripts/pg_overlap_check.py`), `traceability.json`, `source-manifest.json`

## Story traceability

| Story | Steps |
|---|---|
| US2.1 Book a room | 4, 5, 8–11, 13–16 |
| US2.2 Booking times follow the rules | 4, 5, 10, 11, 15, 16 |
| US2.3 A room is never double-booked | 6–12, 13–16 |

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
