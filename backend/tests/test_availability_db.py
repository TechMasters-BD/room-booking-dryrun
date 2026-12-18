"""U4 reads: day_bookings() and free_rooms() on a fresh SQLite file per test.

The day window and the search times are passed in; nothing reads the clock.
"""

from datetime import datetime

import pytest

from roombooker import db


def at(day, hour, minute=0):
    return datetime(2026, 12, day, hour, minute)


DAY_START, DAY_END = at(21, 0), at(22, 0)


@pytest.fixture
def rooms(db_path):
    """Atlas (10), Cove (6) and Boreal (12), created in that order."""
    db.migrate()
    return {
        name: db.create_room(name, name.lower(), capacity)["id"]
        for name, capacity in (("Atlas", 10), ("Cove", 6), ("Boreal", 12))
    }


def book(room_id, start, end, user="Sam"):
    return db.create_booking(room_id, user, start, end)["id"]


class CountingConnection:
    """Wraps a real connection and records every statement it executes."""

    def __init__(self, conn, statements):
        self._conn = conn
        self._statements = statements

    def execute(self, statement, *args):
        self._statements.append(statement)
        return self._conn.execute(statement, *args)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


@pytest.fixture
def statements(monkeypatch):
    """The SQL statements run after this fixture starts, without transaction control."""
    recorded = []
    real_open = db._open
    monkeypatch.setattr(db, "_open", lambda: CountingConnection(real_open(), recorded))

    def queries():
        return [s for s in recorded if s.split()[0].upper() not in ("BEGIN", "COMMIT")]

    return queries


# 8. day_bookings: unknown room -> None; no bookings that day -> []; bookings in the day in
#    start order as datetime pairs; a booking only touching the day is left out
def test_day_bookings_of_an_unknown_room_is_none(rooms):
    assert db.day_bookings(999, DAY_START, DAY_END) is None


def test_day_bookings_of_a_room_with_none_that_day_is_empty(rooms):
    book(rooms["Atlas"], at(22, 10), at(22, 11))
    book(rooms["Cove"], at(21, 10), at(21, 11))

    assert db.day_bookings(rooms["Atlas"], DAY_START, DAY_END) == []


def test_day_bookings_are_the_rooms_bookings_in_the_day_in_start_order(rooms):
    atlas = rooms["Atlas"]
    book(atlas, at(21, 14), at(21, 15))
    book(atlas, at(21, 23), at(22, 0, 30))
    book(atlas, at(21, 9), at(21, 10, 15))
    book(atlas, at(20, 22), at(21, 0))  # ends at the day start: only touches
    book(atlas, at(22, 0, 30), at(22, 1))  # the next day
    book(rooms["Boreal"], at(21, 10), at(21, 11))  # another room

    assert db.day_bookings(atlas, DAY_START, DAY_END) == [
        (at(21, 9), at(21, 10, 15)),
        (at(21, 14), at(21, 15)),
        (at(21, 23), at(22, 0, 30)),
    ]


def test_day_bookings_include_one_from_the_day_before_unclipped(rooms):
    book(rooms["Cove"], at(20, 23), at(21, 0, 30))

    assert db.day_bookings(rooms["Cove"], DAY_START, DAY_END) == [(at(20, 23), at(21, 0, 30))]


# 9. free_rooms: enough seats and no overlapping booking, in room-list order (AC4.2.1)
def test_free_rooms_lists_rooms_with_enough_seats_and_no_overlap(rooms):
    book(rooms["Boreal"], at(21, 10), at(21, 11))

    assert db.free_rooms(8, at(21, 10), at(21, 11)) == [
        {"id": rooms["Atlas"], "name": "Atlas", "capacity": 10},
    ]


def test_free_rooms_lists_a_room_whose_booking_only_touches(rooms):
    book(rooms["Boreal"], at(21, 9), at(21, 10))
    book(rooms["Atlas"], at(21, 11), at(21, 12))

    listed = db.free_rooms(8, at(21, 10), at(21, 11))

    assert [room["name"] for room in listed] == ["Atlas", "Boreal"]


def test_free_rooms_are_ordered_by_name_ignoring_case_then_id(rooms):
    db.create_room("atlas annex", "atlas annex", 4)
    db.create_room("Zed", "zed", 4)

    listed = db.free_rooms(1, at(21, 10), at(21, 11))

    assert [room["name"] for room in listed] == ["Atlas", "atlas annex", "Boreal", "Cove", "Zed"]


def test_free_rooms_is_empty_when_nothing_fits(rooms):
    book(rooms["Boreal"], at(21, 10, 30), at(21, 11, 30))

    assert db.free_rooms(11, at(21, 10), at(21, 11)) == []
    assert db.free_rooms(1001, at(21, 10), at(21, 11)) == []


# 10. each call runs exactly one SQL statement (NFR1.16)
def test_each_read_runs_one_statement(rooms, statements):
    db.day_bookings(rooms["Atlas"], DAY_START, DAY_END)
    assert len(statements()) == 1

    db.free_rooms(8, at(21, 10), at(21, 11))
    assert len(statements()) == 2


# 11. neither result carries a user name (S4.2)
def test_no_result_carries_a_user_name(rooms):
    book(rooms["Atlas"], at(21, 10), at(21, 11), user="Zebediah")

    day = db.day_bookings(rooms["Atlas"], DAY_START, DAY_END)
    found = db.free_rooms(1, at(21, 12), at(21, 13))

    assert "Zebediah" not in repr(day) + repr(found)
    assert {key for room in found for key in room} == {"id", "name", "capacity"}
