# Cross-Unit Traceability — Room Booker

Source: `aidlc engine sensor-traceability --stage build-and-test`, run 2026-12-18, which reads every unit's Code Generation `traceability.json`.

**Verdict: PASS.** Every functional requirement, inception NFR group and acceptance criterion is built by at least one unit. Nothing is uncovered, and nothing was handed off without being built.

## Functional requirements

| Requirement | Covered through | Built by |
|---|---|---|
| FR1.1, FR1.2 | AC1.1.1–AC1.1.4, AC1.2.1–AC1.2.3 | U1 |
| FR2.1–FR2.6 | AC2.1.1–AC2.1.5, AC2.2.1–AC2.2.4, AC2.3.1–AC2.3.5 | U2 |
| FR3.1, FR3.2 | AC3.1.1–AC3.1.3, AC3.2.1–AC3.2.3 | U3 |
| FR4.1 | AC2.1.x, AC3.1.x | U2, U3 |
| FR5.1 | AC5.1.1–AC5.1.3 | U1, U5 |
| FR6.1–FR6.6 | AC1.x, AC2.x, AC3.1.x, AC5.1.x | U1, U2, U3, U5 |
| FR7.1, FR7.2 | AC4.1.1–AC4.1.4, AC4.2.1–AC4.2.3 | U4 |

## Acceptance criteria

| Criterion | Unit | Target file |
|---|---|---|
| AC1.1.1 | u1-skeleton | `backend/roombooker/api.py` |
| AC1.1.2 | u1-skeleton | `frontend/src/components/RoomForm.jsx` |
| AC1.1.3 | u1-skeleton | `backend/roombooker/rooms.py` |
| AC1.1.4 | u1-skeleton | `backend/roombooker/db.py` |
| AC1.2.1, AC1.2.2 | u1-skeleton | `frontend/src/pages/RoomsPage.jsx` |
| AC1.2.3 | u1-skeleton | `backend/tests/test_db.py` |
| AC2.1.1 | u2-book-a-room | `backend/roombooker/api.py` |
| AC2.1.2 | u2-book-a-room | `backend/roombooker/bookings.py` |
| AC2.1.3 | u2-book-a-room | `backend/roombooker/db.py` |
| AC2.1.4 | u2-book-a-room | `backend/tests/test_bookings.py` |
| AC2.1.5 | u2-book-a-room | `frontend/src/components/BookingForm.jsx` |
| AC2.2.1–AC2.2.4 | u2-book-a-room | `backend/roombooker/bookings.py` |
| AC2.3.1 | u2-book-a-room | `frontend/src/pages/BookPage.jsx` |
| AC2.3.2, AC2.3.3 | u2-book-a-room | `backend/tests/test_booking_db.py` |
| AC2.3.4 | u2-book-a-room | `backend/tests/test_booking_api.py` |
| AC2.3.5 | u2-book-a-room | `backend/roombooker/db.py` |
| AC3.1.1 | u3-my-bookings | `backend/roombooker/db.py` |
| AC3.1.2 | u3-my-bookings | `frontend/src/pages/MyBookingsPage.jsx` |
| AC3.1.3 | u3-my-bookings | `backend/roombooker/api.py` |
| AC3.2.1, AC3.2.2 | u3-my-bookings | `backend/roombooker/db.py` |
| AC3.2.3 | u3-my-bookings | `backend/roombooker/bookings.py` |
| AC4.1.1–AC4.1.3 | u4-availability | `backend/roombooker/availability.py` |
| AC4.1.4 | u4-availability | `backend/roombooker/api.py` |
| AC4.2.1 | u4-availability | `backend/roombooker/db.py` |
| AC4.2.2 | u4-availability | `frontend/src/components/RoomFinder.jsx` |
| AC4.2.3 | u4-availability | `backend/roombooker/api.py` |
| AC5.1.1 | u1-skeleton, u5-packaging | `backend/roombooker/api.py`, `backend/scripts/smoke_check.py` |
| AC5.1.2 | u1-skeleton, u5-packaging | `frontend/src/components/ApiBadge.jsx`, `docs/deploy.md` |
| AC5.1.3 | u1-skeleton, u5-packaging | `frontend/src/components/ApiBadge.jsx`, `frontend/nginx.conf` |

Frontend criteria (AC1.1.2, AC1.2.x, AC2.1.5, AC2.3.1, AC3.1.2, AC4.2.2, AC5.1.2, AC5.1.3) were checked in jsdom, not in a real browser. The deploy halves of AC5.1.x (through nginx on port 8080) have not run yet; see the matrix in `build-and-test-summary.md`.

## Inception NFR groups

| Group | Detailed targets | Built by |
|---|---|---|
| NFR1 (speed and concurrency) | NFR1.1–NFR1.17 | U2, U3, U4, U5 |
| NFR2 (errors) | NFR2.1–NFR2.6 | U1, U2, U3, U4, U5 |
| NFR3 (time) | NFR3.1–NFR3.7 | U1, U2, U3, U4, U5 |
| NFR4 (one check) | NFR4.1–NFR4.5 | U1, U2, U3, U4, U5 |
| NFR5 (data and size) | NFR5.1–NFR5.13 | U1, U2, U3, U4, U5 |

Marked N/A with a reason:

- **u3 NFR1.10:** the index was left out by the person's choice (Q1 = A). Hand timing shows p95 9.7 ms without it.
- **u2 NFR5.5:** a data-size expectation only, with nothing to build.
- **u2 NFR5.1:** a U1 requirement cited as a source; U1 built it.
- **u3 NFR5.5:** a U2 expectation cited as a source.

## Uncovered elements

None.
