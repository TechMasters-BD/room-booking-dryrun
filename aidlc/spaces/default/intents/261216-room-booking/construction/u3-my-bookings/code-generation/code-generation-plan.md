# Code Generation Plan — U3 `u3-my-bookings` (My bookings)

## Summary

- Builds: `GET /api/bookings/mine` (your not-yet-ended bookings, earliest first), `DELETE /api/bookings/{id}` (204; 403 someone else's; 404 unknown or bad id; 409 already started), the My bookings page with the inline "Cancel this booking?" confirm, a PostgreSQL double-cancel round in the overlap check script, and the U2 fix so a huge room id answers 404 instead of 500
- Touches: `backend/roombooker/` (`bookings.py`, `db.py`, `api.py` changed), `backend/tests/` (`test_my_bookings.py`, `test_my_bookings_db.py`, `test_my_bookings_api.py` new; one new regression test added to `test_booking_api.py`, existing assertions untouched), `backend/scripts/pg_overlap_check.py` (new round), `frontend/src/` (`api.js`, `App.jsx`, `styles.css` changed; `pages/MyBookingsPage.jsx`, `components/BookingRow.jsx` and their tests new; `api.test.js` gains tests), `docs/deploy.md` (one optional by-hand line)
- Tests: about 35 written first — about 25 pytest (id rules, list, cancel, race, PostgreSQL time form helper, U2 fix) and about 10 Vitest + Testing Library (api calls, page states, row confirm)
- No schema change (your answer in `code-generation-questions.md`, Q1 = A: no index); the U1 and U2 schema tests stay as they are

Sources: `functional-spec.md`, `rules.md`, `entities.md` (U3 Functional Design) and its review; the six U3 NFR Requirements files and review; the six U3 NFR Design files (`reliability-design.md` R2–R6, `security-design.md`, `performance-design.md`, `scalability-design.md`, `observability-design.md`, `logical-components.md`) and review; `infrastructure-specification.md`, `monitoring-design.md`, `cicd-pipeline.md` (U3 Infrastructure Design) and review; `contract-summary.md`; `unit-of-work.md`; `requirements.md`; mockups M0 and M4; U1, U2 and U5 code as built; the Testing Contract (TDD, Minimal strategy, workshop scope).

Methodology: TDD. For every behaviour a failing test is written and run first, then the least code that passes, then a tidy-up while green. No existing assertion is changed.

## Steps

### Step 1 — Test runners ready
- [x] Run both commands from `unit-test-instructions.md` before any U3 test exists; record that both runners start and the U3 files are not found; the rest of the suite is green

### Step 2 — Id and caller rules (pure): Red
- [x] `backend/tests/test_my_bookings.py`, failing first:
  1. `booking_id`: `"5"` → 5; `"2147483647"` accepted; `"0"`, `"2147483648"`, `" 5"`, `"+5"`, `"5_0"`, `"٥"`, `"abc"`, `""`, `"12345678901"` → `BookingIdInvalid` (BR7.2, S3.3)
  2. `read_booking` with `room_id` `0` and `2**70` → `RoomOutOfRange`, which is a `BookingInputError` (BR7.8)
- [x] Run; record the failing output

### Step 3 — Id and caller rules: Green and Refactor
- [x] `bookings.py`: `BookingIdInvalid`, `booking_id(text)` (`re.fullmatch(r"[0-9]{1,10}", text)` and range), `RoomOutOfRange` raised by `read_booking` for an int outside 1 … 2147483647
- [x] Run; green; tidy

### Step 4 — List and cancel in the database: Red
- [x] `backend/tests/test_my_bookings_db.py`, fresh SQLite file each, fixed `now` 2026-12-21 14:05:
  3. `list_bookings_for("Sam", now)`: Sam's two upcoming bookings (14:00 tomorrow and 10:00 tomorrow) in start order, Alex's not shown, "sam"'s not shown (BR6.2, BR6.4, AC3.1.1)
  4. an in-progress booking (14:00–15:00 today) is listed; an ended one (12:00–13:00 today) is not (BR6.3)
  5. no bookings → `[]` (BR6.5)
  6. each item has `id`, `room_id`, `room_name`, `user`, `start`, `end` with times `YYYY-MM-DDTHH:MM:SS`
  7. `_time_out` returns text unchanged and turns a `datetime` into `YYYY-MM-DDTHH:MM:SS` (PostgreSQL form, NFR3.5)
  8. `cancel_booking(id, "Sam", now)` on Sam's upcoming booking deletes it; then the same slot can be booked again by Alex (BR7.6, NFR1.11)
  9. unknown id → `BookingNotFound`; Alex's booking → `NotYourBooking` and it stays; Sam's in-progress booking → `BookingStarted` and it stays (BR7.3–BR7.5)
  10. a name like `'; DROP TABLE bookings; --` lists `[]` and the table still answers (S3.1)
  11. two threads cancel the same booking at once (barrier), 20 rounds: exactly one cancel and one `BookingNotFound` per round, never "database is locked" (BR7.7, S3.4)
- [x] Run; record the failing output

### Step 5 — List and cancel: Green and Refactor
- [x] `db.py`: `SELECT_MY_BOOKINGS` (join rooms, `user_name = ? AND end_at > ?`, `ORDER BY start_at, id`); `list_bookings_for(user, now)` with `connect()`; `_time_out`; `DELETE_MY_BOOKING` (`DELETE FROM bookings WHERE id = ? AND user_name = ? AND start_at > ? RETURNING id`) then `SELECT user_name, start_at FROM bookings WHERE id = ?` when nothing was deleted, both in `write()`; a row gone by then is `BookingNotFound`; `BookingNotFound`, `NotYourBooking`, `BookingStarted`
- [x] Run; green; ruff clean; tidy

### Step 6 — API: Red
- [x] `backend/tests/test_my_bookings_api.py` with U2's replaceable `api.now` fixed at 2026-12-21 14:05:
  12. `GET /api/bookings/mine` without or with a blank `X-User` → 400 `{"detail": "Your name is required."}` (AC3.1.3)
  13. Sam sees only Sam's not-yet-ended bookings, earliest first (AC3.1.1); none → `[]` (AC3.1.2)
  14. `DELETE` own upcoming booking → 204 with no body, then it is gone from the list (AC3.2.1)
  15. `DELETE` Alex's → 403 `{"detail": "You can only cancel your own bookings."}`, booking stays, body holds no name (AC3.2.2, S3.5)
  16. `DELETE /api/bookings/999` → 404 "Booking not found." (AC3.2.3); `/api/bookings/abc`, `/0`, `/99999999999` → 404 JSON, never 422 (NFR2.5)
  17. `DELETE` own in-progress booking → 409 "This booking has already started." (BR7.5)
  18. `DELETE` without `X-User` → 400
  19. the request log line for a U3 call does not contain the `X-User` name (O3.2)
- [x] In `backend/tests/test_booking_api.py`, add (no existing test changed) `POST /api/bookings` with `room_id` `2**70` and `0` → 404 "Room not found." (NFR1.12)
- [x] Run; record the failing output

### Step 7 — API: Green and Refactor
- [x] `api.py`: `GET /api/bookings/mine` (declared before the `{booking_id}` route), `DELETE /api/bookings/{booking_id}` with `booking_id: str`, mapping the errors to 400/404/403/409 and 204 `Response(status_code=204)`; in `create_booking`, `except RoomOutOfRange` before `except BookingInputError` → 404 "Room not found."
- [x] Run; green; tidy

### Step 8 — PostgreSQL double-cancel round
- [x] `backend/scripts/pg_overlap_check.py`: after the booking rounds, 20 rounds of two threads cancelling one fresh future booking with `db.cancel_booking`: exactly one success and one `BookingNotFound`; also check `list_bookings_for` returns times as `YYYY-MM-DDTHH:MM:SS`; clean up; PASS line updated
- [x] Check: `python -m py_compile`, ruff clean; it still refuses to run without a `postgresql://` `DATABASE_URL` (no PostgreSQL here; CI's `postgres` job runs it)

### Step 9 — Frontend API calls: Red, then Green
- [x] `frontend/src/api.test.js` (new tests only): `listMyBookings()` sends `GET /api/bookings/mine` with `X-User`; `cancelBooking(7)` sends `DELETE /api/bookings/7` with `X-User` and resolves on 204; a 409 rejects with the API `detail`; a network failure rejects with "API not reachable"
- [x] Run; record Red; then add `listMyBookings`, `cancelBooking` (and a `deleteJson` helper beside `getJson`/`postJson`) in `api.js`; run; green

### Step 10 — My bookings page: Red
- [x] `frontend/src/pages/MyBookingsPage.test.jsx` and `frontend/src/components/BookingRow.test.jsx` (fetch mocked, fixed `Date`):
  20. "Loading your bookings..." first, then rows earliest first with `YYYY-MM-DD HH:MM` times (BR8.2)
  21. empty → "You have no bookings yet." with a link to Book (BR8.6)
  22. upcoming row has Cancel; in-progress row shows "In progress" and no Cancel (BR8.3)
  23. Cancel → "Cancel this booking?" with "Yes, cancel" and "No"; No restores the row; only one row confirms at a time (BR8.4)
  24. Yes → 204 removes the row and shows "Booking cancelled." (BR8.5)
  25. 403 → detail next to the row, row stays; 409 → row turns "In progress" with the detail; 404 → row removed, detail shown above the list (NFR1.13)
  26. no stored name → the name form appears first (BR8.1); API down → "API not reachable"
- [x] Run; record the failing output

### Step 11 — My bookings page: Green and Refactor
- [x] `MyBookingsPage.jsx`, `BookingRow.jsx`; `App.jsx` adds the `myBookings` page for `/my-bookings` (the top-bar link already points there); styles in `styles.css`; plain English text
- [x] Run; green; tidy

### Step 12 — Deploy note
- [x] `docs/deploy.md`: one optional by-hand line — while the smoke check's future booking has not ended, set the name to `smoke-check`, open My bookings and see it listed (it may be cancelled there if it has not started)

### Step 13 — Whole check and timing
- [x] `make verify` passes
- [x] Hand timing (NFR1.9), U2's method: scratch SQLite file with 50 rooms and 5,000 bookings, uvicorn, 400 calls of each U3 endpoint with httpx; p95 under 200 ms; scratch files deleted
- [x] `git status`: only the files in the Summary changed or added; no person's file changed

### Step 14 — Records
- [x] `code-summary.md` (what was built, the contract change: DELETE gains 409 and a 404 for a bad id, closing open question C1; no index by your choice), `traceability.json`, `source-manifest.json`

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
