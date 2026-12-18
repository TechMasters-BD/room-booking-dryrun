# Scalability Design — U2 `u2-book-a-room`

Sources: U2 `scalability-requirements.md` (NFR1.4, NFR1.5, NFR5.5), `reliability-design.md` in this folder.

- **NFR1.4**: correctness under concurrency comes from the database, not from the single API process: PostgreSQL's exclusion constraint and SQLite's single writer plus trigger. The test (`tests/test_concurrency.py`) starts the app on a temporary SQLite file, then for 20 rounds books one fresh slot from two threads released by a `threading.Barrier`, and asserts one 201, one 409 and one stored row per round.
- **NFR1.5**: different rooms and touching slots never conflict in the guard; the test books touching slots and another room in the same round and expects both 201.
- **NFR5.5**: up to 50 rooms and 5,000 bookings; no archiving, partitioning or pooling. One API process.
