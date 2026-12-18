"""Booking data: schema step 2 (the no-overlap guard) on SQLite, and create_booking()."""

import sqlite3
import threading
import time
from datetime import datetime, timedelta

import pytest

from roombooker import db

INSERT_BOOKING = (
    "INSERT INTO bookings (room_id, user_name, start_at, end_at) VALUES (?, ?, ?, ?)"
)


def migrate_to_version_1():
    """A database as U1 left it: only schema step 1."""
    steps = db.STEPS
    db.STEPS = steps[:1]
    try:
        db.migrate()
    finally:
        db.STEPS = steps


def stored_version():
    with db.connect() as conn:
        return [row[0] for row in conn.execute("SELECT version FROM schema_version")]


def schema_names(kind):
    with db.connect() as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type = ?", (kind,)).fetchall()
    return {row[0] for row in rows}


def add_room(name="Atlas"):
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO rooms (name, name_key, capacity) VALUES (?, ?, 8)", (name, name.lower())
        )
        return conn.execute("SELECT id FROM rooms WHERE name = ?", (name,)).fetchone()[0]


def insert_booking(room_id, start_at, end_at):
    with db.connect() as conn:
        conn.execute(INSERT_BOOKING, (room_id, "Sam", start_at, end_at))


def booking_count():
    with db.connect() as conn:
        return conn.execute("SELECT count(*) FROM bookings").fetchone()[0]


# 9. a fresh start ends at version 2 with the index and both triggers (NFR5.6, NFR1.2)
def test_fresh_start_ends_at_version_2_with_the_guard(db_path):
    db.migrate()

    assert stored_version() == [2]
    assert "bookings_room_start" in schema_names("index")
    assert {"bookings_no_overlap_insert", "bookings_no_overlap_update"} <= schema_names(
        "trigger"
    )


# 10. a version-1 file upgrades to 2 and keeps its booking; a second start is harmless (NFR5.6)
def test_version_1_file_upgrades_and_keeps_its_bookings(db_path):
    migrate_to_version_1()
    room_id = add_room()
    insert_booking(room_id, "2026-12-22T10:00:00", "2026-12-22T11:00:00")
    assert stored_version() == [1]

    db.migrate()
    db.migrate()

    assert stored_version() == [2]
    with db.connect() as conn:
        rows = conn.execute("SELECT room_id, start_at, end_at FROM bookings").fetchall()
    assert [tuple(row) for row in rows] == [
        (room_id, "2026-12-22T10:00:00", "2026-12-22T11:00:00")
    ]


# 11. a version-1 file already holding an overlap cannot upgrade; version stays 1 (NFR5.7)
def test_version_1_file_with_overlapping_bookings_does_not_upgrade(db_path):
    migrate_to_version_1()
    room_id = add_room()
    insert_booking(room_id, "2026-12-22T10:00:00", "2026-12-22T11:00:00")
    insert_booking(room_id, "2026-12-22T10:30:00", "2026-12-22T11:30:00")

    with pytest.raises(db.SchemaStepError, match="bookings already overlap"):
        db.migrate()

    assert stored_version() == [1]
    assert "bookings_no_overlap_insert" not in schema_names("trigger")


# 12. a direct overlapping insert is refused by the database (AC2.3.5, NFR1.6)
@pytest.mark.parametrize(
    "start_at, end_at",
    [
        ("2026-12-22T10:00:00", "2026-12-22T11:00:00"),
        ("2026-12-22T10:30:00", "2026-12-22T11:30:00"),
        ("2026-12-22T09:30:00", "2026-12-22T10:15:00"),
        ("2026-12-22T10:15:00", "2026-12-22T10:45:00"),
        ("2026-12-22T09:00:00", "2026-12-22T12:00:00"),
    ],
)
def test_database_refuses_a_direct_overlapping_insert(db_path, start_at, end_at):
    db.migrate()
    room_id = add_room()
    insert_booking(room_id, "2026-12-22T10:00:00", "2026-12-22T11:00:00")

    with pytest.raises(sqlite3.IntegrityError, match="^booking overlaps$"):
        insert_booking(room_id, start_at, end_at)

    assert booking_count() == 1


# 13. touching bookings and the same slot in another room are accepted (AC2.3.2, AC2.3.3)
def test_touching_and_other_room_bookings_are_accepted(db_path):
    db.migrate()
    atlas = add_room("Atlas")
    boreal = add_room("Boreal")
    insert_booking(atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00")

    insert_booking(atlas, "2026-12-22T11:00:00", "2026-12-22T12:00:00")
    insert_booking(atlas, "2026-12-22T09:00:00", "2026-12-22T10:00:00")
    insert_booking(boreal, "2026-12-22T10:00:00", "2026-12-22T11:00:00")

    assert booking_count() == 4


# 14. an update moving a booking onto another's slot is refused; other updates work (NFR1.6)
def test_database_refuses_an_overlapping_update(db_path):
    db.migrate()
    room_id = add_room()
    insert_booking(room_id, "2026-12-22T10:00:00", "2026-12-22T11:00:00")
    insert_booking(room_id, "2026-12-22T12:00:00", "2026-12-22T13:00:00")

    with pytest.raises(sqlite3.IntegrityError, match="^booking overlaps$"):
        with db.connect() as conn:
            conn.execute(
                "UPDATE bookings SET start_at = ? WHERE start_at = ?",
                ("2026-12-22T10:30:00", "2026-12-22T12:00:00"),
            )

    with db.connect() as conn:
        # Moving a booking within its own time, or renaming it, overlaps nothing else.
        conn.execute(
            "UPDATE bookings SET end_at = ?, user_name = ? WHERE start_at = ?",
            ("2026-12-22T11:30:00", "Alex", "2026-12-22T10:00:00"),
        )
        rows = conn.execute("SELECT user_name, end_at FROM bookings ORDER BY start_at").fetchall()
    assert [tuple(row) for row in rows] == [
        ("Alex", "2026-12-22T11:30:00"),
        ("Sam", "2026-12-22T13:00:00"),
    ]


# --- create_booking -----------------------------------------------------------------------

TEN = datetime(2026, 12, 22, 10, 0)
ELEVEN = datetime(2026, 12, 22, 11, 0)


# 15. create_booking returns id, room_id, room_name, user, start, end (BR4.12)
def test_create_booking_returns_the_stored_booking(db_path):
    db.migrate()
    room = db.create_room("Atlas", "atlas", 8)

    booking = db.create_booking(room["id"], "Sam", TEN, ELEVEN)

    assert isinstance(booking["id"], int)
    assert booking == {
        "id": booking["id"],
        "room_id": room["id"],
        "room_name": "Atlas",
        "user": "Sam",
        "start": "2026-12-22T10:00:00",
        "end": "2026-12-22T11:00:00",
    }
    with db.connect() as conn:
        rows = conn.execute("SELECT user_name, start_at, end_at FROM bookings").fetchall()
    assert [tuple(row) for row in rows] == [("Sam", "2026-12-22T10:00:00", "2026-12-22T11:00:00")]


# 16. an unknown room raises RoomNotFound and stores nothing (BR4.4, AC2.1.3)
def test_create_booking_for_an_unknown_room_raises_room_not_found(db_path):
    db.migrate()

    with pytest.raises(db.RoomNotFound):
        db.create_booking(999, "Sam", TEN, ELEVEN)

    assert booking_count() == 0


def test_room_exists(db_path):
    db.migrate()
    room = db.create_room("Atlas", "atlas", 8)

    assert db.room_exists(room["id"]) is True
    assert db.room_exists(999) is False


# 17. only the overlap refusal becomes BookingOverlap; another database error stays itself
#     (BR4.10, S2.5)
def test_overlapping_booking_raises_booking_overlap(db_path):
    db.migrate()
    room = db.create_room("Atlas", "atlas", 8)
    db.create_booking(room["id"], "Sam", TEN, ELEVEN)

    with pytest.raises(db.BookingOverlap):
        db.create_booking(room["id"], "Alex", TEN + timedelta(minutes=30), ELEVEN)

    assert booking_count() == 1


def test_other_database_errors_are_not_booking_overlap(db_path):
    db.migrate()
    room = db.create_room("Atlas", "atlas", 8)

    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed") as caught:
        db.create_booking(room["id"], "Sam", ELEVEN, TEN)

    assert not isinstance(caught.value, db.BookingOverlap)
    assert booking_count() == 0


def book(barrier, outcomes, room_id, slot, user):
    """Wait for the other thread, then book; record "booked", "overlap" or the error."""
    barrier.wait()
    try:
        db.create_booking(room_id, user, *slot)
        outcomes.append("booked")
    except db.BookingOverlap:
        outcomes.append("overlap")
    except Exception as error:  # anything else (e.g. "database is locked") fails the test
        outcomes.append(repr(error))


# 18. two threads booking overlapping slots at the same moment, 20 rounds: exactly one wins
#     each round, the other gets BookingOverlap, never "database is locked" (NFR1.4, NFR1.7,
#     AC2.3.4); the whole run stays under 10 seconds (NFR1.3)
def test_concurrent_overlapping_bookings_leave_exactly_one(db_path):
    db.migrate()
    room_id = db.create_room("Atlas", "atlas", 8)["id"]
    started = time.perf_counter()

    for round_number in range(20):
        start = datetime(2026, 12, 22, 0, 0) + timedelta(hours=round_number)
        half_past = start + timedelta(minutes=30)
        slots = [(start, start + timedelta(hours=1)), (half_past, half_past + timedelta(hours=1))]
        barrier = threading.Barrier(2)
        outcomes = []
        threads = [
            threading.Thread(target=book, args=(barrier, outcomes, room_id, slots[0], "Sam")),
            threading.Thread(target=book, args=(barrier, outcomes, room_id, slots[1], "Alex")),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        assert sorted(outcomes) == ["booked", "overlap"], f"round {round_number}: {outcomes}"

    assert booking_count() == 20
    assert time.perf_counter() - started < 10


class RecordingConnection:
    """Stands in for a psycopg connection: records each statement, answers a room name and
    then a booking id."""

    def __init__(self, statements):
        self._statements = statements
        self._rows = [("Atlas",), (7,)]

    def execute(self, statement, *args):
        self._statements.append(statement)
        return self

    def fetchone(self):
        return self._rows.pop(0)

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


# 19. Performance Validation found clashing PostgreSQL inserts deadlocking (500, not 409).
#     On PostgreSQL the room is looked up with a row lock, so bookings for one room wait in
#     line and the later one meets the exclusion constraint (409) instead of a deadlock.
def test_postgresql_booking_locks_the_room_row_first(monkeypatch):
    statements = []
    monkeypatch.setattr(db, "engine", lambda: db.POSTGRESQL)
    monkeypatch.setattr(db, "_open", lambda: RecordingConnection(statements))

    booking = db.create_booking(
        3, "Sam", datetime(2026, 12, 22, 10, 0), datetime(2026, 12, 22, 11, 0)
    )

    assert statements[0] == "SELECT name FROM rooms WHERE id = %s FOR UPDATE"
    assert statements[1].startswith("INSERT INTO bookings")
    assert booking["id"] == 7
