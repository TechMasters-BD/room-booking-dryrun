"""Database behaviour: schema step 1, its constraints, and the data-access functions."""

import logging
import sqlite3

import pytest

from roombooker import db


def insert_room(conn, name, name_key, capacity):
    conn.execute(
        "INSERT INTO rooms (name, name_key, capacity) VALUES (?, ?, ?)",
        (name, name_key, capacity),
    )


def insert_booking(conn, room_id, start_at, end_at):
    conn.execute(
        "INSERT INTO bookings (room_id, user_name, start_at, end_at) VALUES (?, ?, ?, ?)",
        (room_id, "Sam", start_at, end_at),
    )


def table_names(conn):
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
    return {row[0] for row in rows}


# 1. starting creates schema_version (version 1), rooms and bookings (BR3.2, NFR5.2)
def test_migrate_creates_schema_version_rooms_and_bookings(db_path):
    db.migrate()

    with db.connect() as conn:
        assert {"schema_version", "rooms", "bookings"} <= table_names(conn)
        versions = conn.execute("SELECT version FROM schema_version").fetchall()
    assert [row[0] for row in versions] == [len(db.STEPS)]


# 2. starting twice on the same file works and keeps the data (NFR5.1, NFR5.2, AC1.2.3)
def test_migrate_twice_keeps_data(db_path):
    db.migrate()
    with db.connect() as conn:
        insert_room(conn, "Atlas", "atlas", 8)

    db.migrate()

    with db.connect() as conn:
        rooms = conn.execute("SELECT name, capacity FROM rooms").fetchall()
        versions = conn.execute("SELECT version FROM schema_version").fetchall()
    assert [tuple(row) for row in rooms] == [("Atlas", 8)]
    assert [row[0] for row in versions] == [len(db.STEPS)]


# 3. a stored version above the build's last step: the older build runs with one warning and
#    leaves the version alone, because schema steps only add (NFR5.2; U2 rollback Q1 = A)
def test_migrate_runs_on_a_newer_stored_version_with_a_warning(db_path, caplog):
    db.migrate()
    with db.connect() as conn:
        conn.execute("UPDATE schema_version SET version = 99")
    caplog.set_level(logging.WARNING, logger="roombooker")

    db.migrate()

    with db.connect() as conn:
        versions = conn.execute("SELECT version FROM schema_version").fetchall()
    assert [row[0] for row in versions] == [99]
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "newer than this build" in warnings[0].getMessage()


# 4. two rooms with the same name_key are refused by the database (BR1.3)
def test_database_refuses_duplicate_name_key(db_path):
    db.migrate()
    with db.connect() as conn:
        insert_room(conn, "Atlas", "atlas", 8)

    with pytest.raises(sqlite3.IntegrityError):
        with db.connect() as conn:
            insert_room(conn, "ATLAS", "atlas", 4)


# 5. capacity 0 and 1001 refused by the database check (BR1.2, S1.2)
@pytest.mark.parametrize("capacity", [0, 1001])
def test_database_refuses_capacity_out_of_range(db_path, capacity):
    db.migrate()

    with pytest.raises(sqlite3.IntegrityError):
        with db.connect() as conn:
            insert_room(conn, "Atlas", "atlas", capacity)


# 6. a booking with an unknown room_id is refused (foreign keys on, NFR5.3)
def test_database_refuses_booking_for_unknown_room(db_path):
    db.migrate()

    with pytest.raises(sqlite3.IntegrityError):
        with db.connect() as conn:
            insert_booking(conn, 999, "2026-12-21T10:00:00", "2026-12-21T11:00:00")


# 7. a booking with end_at <= start_at is refused (BR3.3, NFR3.1)
@pytest.mark.parametrize(
    "start_at, end_at",
    [
        ("2026-12-21T10:00:00", "2026-12-21T10:00:00"),
        ("2026-12-21T11:00:00", "2026-12-21T10:00:00"),
    ],
)
def test_database_refuses_booking_ending_before_it_starts(db_path, start_at, end_at):
    db.migrate()
    with db.connect() as conn:
        insert_room(conn, "Atlas", "atlas", 8)
        room_id = conn.execute("SELECT id FROM rooms").fetchone()[0]

    with pytest.raises(sqlite3.IntegrityError):
        with db.connect() as conn:
            insert_booking(conn, room_id, start_at, end_at)


# 8. create_room(name, name_key, capacity) returns id, name, capacity (BR1.4)
def test_create_room_returns_the_stored_room(db_path):
    db.migrate()

    room = db.create_room("Atlas", "atlas", 8)

    assert isinstance(room["id"], int)
    assert room == {"id": room["id"], "name": "Atlas", "capacity": 8}


# 9. create_room with an existing name_key raises DuplicateRoomName (BR1.3)
def test_create_room_with_taken_name_key_raises_duplicate(db_path):
    db.migrate()
    db.create_room("Atlas", "atlas", 8)

    with pytest.raises(db.DuplicateRoomName):
        db.create_room("ATLAS", "atlas", 4)

    assert [room["name"] for room in db.list_rooms()] == ["Atlas"]


# 10. list_rooms() returns rooms sorted by name_key, empty list when none (BR1.5)
def test_list_rooms_is_empty_then_sorted_by_name_key(db_path):
    db.migrate()
    assert db.list_rooms() == []

    db.create_room("boreal", "boreal", 12)
    db.create_room("Atlas", "atlas", 8)
    db.create_room("Ceres", "ceres", 4)

    assert [room["name"] for room in db.list_rooms()] == ["Atlas", "boreal", "Ceres"]
    assert db.list_rooms()[0] == {"id": db.list_rooms()[0]["id"], "name": "Atlas", "capacity": 8}
