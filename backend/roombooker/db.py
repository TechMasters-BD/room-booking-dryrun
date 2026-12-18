"""The only module that talks to the database.

DATABASE_URL unset: a SQLite file (ROOMBOOKER_DB_PATH, else backend/roombooker.db).
DATABASE_URL set to a postgresql:// URL: PostgreSQL through psycopg (the `postgres` extra).

The schema changes only through numbered, add-only steps (STEPS). On start, migrate() runs
every step above the stored version in one transaction. Step 1 is U1's rooms and bookings
tables; step 2 is U2's no-overlap guard (SQLite triggers, PostgreSQL exclusion constraint).
Never drop, rename or alter: an older build must still run against a newer schema (it logs a
warning and starts).
"""

import logging
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("roombooker")

SQLITE = "sqlite"
POSTGRESQL = "postgresql"

# Statements are written with "?" placeholders; psycopg wants "%s". Chosen here, in one place.
PLACEHOLDERS = {SQLITE: "?", POSTGRESQL: "%s"}

DEFAULT_SQLITE_PATH = Path(__file__).resolve().parent.parent / "roombooker.db"

# Any fixed number shared by every API process; serialises migrate() on PostgreSQL.
MIGRATION_LOCK_KEY = 726121600


class DatabaseConfigError(RuntimeError):
    """DATABASE_URL holds something this build cannot use."""


class DuplicateRoomName(Exception):
    """The database refused a room whose name_key is already taken (BR1.3)."""


class SchemaStepError(RuntimeError):
    """A schema step cannot run on the data this database holds (NFR5.7)."""


# --- Schema steps -------------------------------------------------------------------------

CREATE_SCHEMA_VERSION = "CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)"
SELECT_SCHEMA_VERSION = "SELECT version FROM schema_version"
INSERT_SCHEMA_VERSION = "INSERT INTO schema_version (version) VALUES (?)"
UPDATE_SCHEMA_VERSION = "UPDATE schema_version SET version = ?"

SQLITE_STEP_1 = [
    """CREATE TABLE rooms (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_key TEXT NOT NULL,
        capacity INTEGER NOT NULL CHECK (capacity BETWEEN 1 AND 1000)
    )""",
    "CREATE UNIQUE INDEX rooms_name_key ON rooms (name_key)",
    # start_at / end_at: fixed-width text YYYY-MM-DDTHH:MM:SS, so text order is time order.
    """CREATE TABLE bookings (
        id INTEGER PRIMARY KEY,
        room_id INTEGER NOT NULL REFERENCES rooms (id),
        user_name TEXT NOT NULL,
        start_at TEXT NOT NULL,
        end_at TEXT NOT NULL,
        CHECK (end_at > start_at)
    )""",
]

POSTGRESQL_STEP_1 = [
    """CREATE TABLE rooms (
        id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name text NOT NULL,
        name_key text NOT NULL,
        capacity integer NOT NULL CHECK (capacity BETWEEN 1 AND 1000)
    )""",
    "CREATE UNIQUE INDEX rooms_name_key ON rooms (name_key)",
    """CREATE TABLE bookings (
        id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        room_id integer NOT NULL REFERENCES rooms (id),
        user_name text NOT NULL,
        start_at timestamp without time zone NOT NULL,
        end_at timestamp without time zone NOT NULL,
        CHECK (end_at > start_at)
    )""",
]

# Step 2 (U2): the database itself refuses two bookings of one room that overlap (BR4.11).
# Overlap means other.start < end AND start < other.end, so touching bookings are allowed.

SELECT_OVERLAPPING_PAIR = """SELECT 1 FROM bookings a JOIN bookings b
    ON a.room_id = b.room_id AND a.id < b.id
    AND a.start_at < b.end_at AND b.start_at < a.end_at
    LIMIT 1"""

OVERLAP_MESSAGE = "booking overlaps"


def _refuse_existing_overlaps(conn):
    # A new trigger does not look at rows already stored, so check them first.
    if conn.execute(SELECT_OVERLAPPING_PAIR).fetchone():
        raise SchemaStepError("Step 2: bookings already overlap; fix them before upgrading.")


SQLITE_STEP_2 = [
    _refuse_existing_overlaps,
    "CREATE INDEX bookings_room_start ON bookings (room_id, start_at)",
    f"""CREATE TRIGGER bookings_no_overlap_insert BEFORE INSERT ON bookings
    WHEN EXISTS (
        SELECT 1 FROM bookings
        WHERE room_id = NEW.room_id AND start_at < NEW.end_at AND NEW.start_at < end_at
    )
    BEGIN
        SELECT RAISE(ABORT, '{OVERLAP_MESSAGE}');
    END""",
    f"""CREATE TRIGGER bookings_no_overlap_update BEFORE UPDATE ON bookings
    WHEN EXISTS (
        SELECT 1 FROM bookings
        WHERE room_id = NEW.room_id AND id <> NEW.id
        AND start_at < NEW.end_at AND NEW.start_at < end_at
    )
    BEGIN
        SELECT RAISE(ABORT, '{OVERLAP_MESSAGE}');
    END""",
]

POSTGRESQL_STEP_2 = [
    "CREATE EXTENSION IF NOT EXISTS btree_gist",
    """ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap
    EXCLUDE USING gist (room_id WITH =, tsrange(start_at, end_at, '[)') WITH &&)""",
]

# Numbered steps: STEPS[0] is step 1. Only ever append. A step's list holds SQL text, or a
# function that is called with the open connection.
STEPS = [
    {SQLITE: SQLITE_STEP_1, POSTGRESQL: POSTGRESQL_STEP_1},
    {SQLITE: SQLITE_STEP_2, POSTGRESQL: POSTGRESQL_STEP_2},
]


# --- Connections --------------------------------------------------------------------------


def engine():
    """Which database DATABASE_URL selects: SQLITE or POSTGRESQL."""
    url = os.environ.get("DATABASE_URL", "")
    if not url:
        return SQLITE
    if url.startswith("postgresql://"):
        return POSTGRESQL
    raise DatabaseConfigError("DATABASE_URL must be a postgresql:// URL or unset.")


def sql(statement):
    """The statement with this engine's placeholder style."""
    return statement.replace("?", PLACEHOLDERS[engine()])


def _open():
    if engine() == SQLITE:
        path = os.environ.get("ROOMBOOKER_DB_PATH") or DEFAULT_SQLITE_PATH
        # Autocommit mode: transactions are begun explicitly below.
        conn = sqlite3.connect(path, isolation_level=None)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    import psycopg  # only installed for the PostgreSQL deploy

    return psycopg.connect(os.environ["DATABASE_URL"])


@contextmanager
def _transaction(sqlite_begin):
    conn = _open()
    try:
        if engine() == SQLITE:
            conn.execute(sqlite_begin)
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def connect():
    """One connection for one use: commits on success, rolls back on error, always closes."""
    return _transaction("BEGIN")


def migrate():
    """Run every schema step above the stored version, in one transaction."""
    with _transaction("BEGIN IMMEDIATE") as conn:
        if engine() == POSTGRESQL:
            # Taken before schema_version exists, so two starting processes cannot race.
            conn.execute(sql("SELECT pg_advisory_xact_lock(?)"), (MIGRATION_LOCK_KEY,))
        conn.execute(CREATE_SCHEMA_VERSION)
        row = conn.execute(SELECT_SCHEMA_VERSION).fetchone()
        stored = row[0] if row else 0
        latest = len(STEPS)
        if stored > latest:
            # Steps only add, so an older build still works on a newer schema (team rollback
            # rule: redeploy the previous commit). Run nothing and leave the version alone.
            logger.warning(
                "Database schema is version %d, newer than this build's %d; running anyway "
                "because schema steps only add.",
                stored,
                latest,
            )
            return
        for step in STEPS[stored:]:
            for statement in step[engine()]:
                if callable(statement):
                    statement(conn)
                else:
                    conn.execute(statement)
        if row is None:
            conn.execute(sql(INSERT_SCHEMA_VERSION), (latest,))
        elif stored < latest:
            conn.execute(sql(UPDATE_SCHEMA_VERSION), (latest,))
    if stored < latest:
        logger.info("schema upgraded to version %d", latest)


# --- Rooms --------------------------------------------------------------------------------

INSERT_ROOM = "INSERT INTO rooms (name, name_key, capacity) VALUES (?, ?, ?) RETURNING id"
SELECT_ROOMS = "SELECT id, name, capacity FROM rooms ORDER BY name_key, id"


def _is_unique_violation(error):
    if isinstance(error, sqlite3.IntegrityError):
        return str(error).startswith("UNIQUE constraint failed")
    return getattr(error, "sqlstate", None) == "23505"  # psycopg unique_violation


def create_room(name, name_key, capacity):
    """Store a room; the unique index on name_key refuses a taken name (DuplicateRoomName)."""
    try:
        with connect() as conn:
            room_id = conn.execute(sql(INSERT_ROOM), (name, name_key, capacity)).fetchone()[0]
    except Exception as error:
        if _is_unique_violation(error):
            raise DuplicateRoomName(name) from error
        raise
    return {"id": room_id, "name": name, "capacity": capacity}


def list_rooms():
    """Every room as {id, name, capacity}, sorted by name ignoring case (name_key)."""
    with connect() as conn:
        rows = conn.execute(SELECT_ROOMS).fetchall()
    return [{"id": row[0], "name": row[1], "capacity": row[2]} for row in rows]


# --- Bookings -----------------------------------------------------------------------------

SELECT_ROOM_NAME = "SELECT name FROM rooms WHERE id = ?"
# The room lookup inside create_booking. On PostgreSQL it locks the room's row, so two
# bookings for one room wait in line: two clashing inserts reaching the exclusion constraint
# together can deadlock (Performance Validation: 500 instead of 409). The constraint still
# decides; the lock only orders the inserts. SQLite's BEGIN IMMEDIATE already queues writers.
SELECT_ROOM_FOR_BOOKING = {
    SQLITE: SELECT_ROOM_NAME,
    POSTGRESQL: SELECT_ROOM_NAME + " FOR UPDATE",
}
INSERT_BOOKING = (
    "INSERT INTO bookings (room_id, user_name, start_at, end_at) VALUES (?, ?, ?, ?) RETURNING id"
)


def room_exists(room_id):
    """Whether a room has this id (used to answer 404 before a time rule's 422)."""
    with connect() as conn:
        return conn.execute(sql(SELECT_ROOM_NAME), (room_id,)).fetchone() is not None


class RoomNotFound(Exception):
    """No room has the requested id (BR4.4)."""


class BookingOverlap(Exception):
    """The database refused a booking that overlaps another of the same room (BR4.10)."""


def write():
    """One write transaction: on SQLite it takes the write lock first (BEGIN IMMEDIATE), so
    two writers queue instead of failing with "database is locked" (NFR1.7)."""
    return _transaction("BEGIN IMMEDIATE")


def _is_overlap(error):
    if isinstance(error, sqlite3.IntegrityError):
        return str(error) == OVERLAP_MESSAGE  # the step-2 trigger's RAISE(ABORT, ...)
    return getattr(error, "sqlstate", None) == "23P01"  # psycopg exclusion_violation


def _time_text(moment):
    return moment.isoformat(timespec="seconds")  # always YYYY-MM-DDTHH:MM:SS


def _time_value(moment):
    # SQLite stores fixed-width text (text order is time order); PostgreSQL a timestamp.
    return _time_text(moment) if engine() == SQLITE else moment


def create_booking(room_id, user_name, start_at, end_at):
    """Store a booking (start_at, end_at: datetime) and return it in the API's Booking shape.

    The room lookup and the insert share one transaction. The database guard refuses an
    overlap (BookingOverlap); every other database error is raised unchanged.
    """
    try:
        with write() as conn:
            row = conn.execute(sql(SELECT_ROOM_FOR_BOOKING[engine()]), (room_id,)).fetchone()
            if row is None:
                raise RoomNotFound(room_id)
            values = (room_id, user_name, _time_value(start_at), _time_value(end_at))
            booking_id = conn.execute(sql(INSERT_BOOKING), values).fetchone()[0]
    except Exception as error:
        if _is_overlap(error):
            raise BookingOverlap(room_id) from error
        raise
    return {
        "id": booking_id,
        "room_id": room_id,
        "room_name": row[0],
        "user": user_name,
        "start": _time_text(start_at),
        "end": _time_text(end_at),
    }


# --- My bookings (U3) ---------------------------------------------------------------------

SELECT_MY_BOOKINGS = """SELECT b.id, b.room_id, r.name, b.user_name, b.start_at, b.end_at
    FROM bookings b JOIN rooms r ON r.id = b.room_id
    WHERE b.user_name = ? AND b.end_at > ?
    ORDER BY b.start_at, b.id"""
# Owner and start are part of the delete itself, so a check and the delete cannot be split
# and two cancels of one booking give one success and one BookingNotFound (S3.4, BR7.7).
DELETE_MY_BOOKING = (
    "DELETE FROM bookings WHERE id = ? AND user_name = ? AND start_at > ? RETURNING id"
)
SELECT_BOOKING_OWNER = "SELECT user_name, start_at FROM bookings WHERE id = ?"


class BookingNotFound(Exception):
    """No booking has this id, or it was cancelled a moment ago (BR7.3, BR7.7)."""


class NotYourBooking(Exception):
    """The booking belongs to someone else (BR7.4)."""


class BookingStarted(Exception):
    """The booking has started, so it can no longer be cancelled (BR7.5)."""


def _time_out(value):
    """A stored time in the API form YYYY-MM-DDTHH:MM:SS: SQLite gives that text already,
    PostgreSQL gives a datetime (NFR3.5)."""
    return value if isinstance(value, str) else _time_text(value)


def list_bookings_for(user_name, now):
    """The caller's bookings that have not ended at `now`, earliest start first (BR6.2-BR6.5).

    user_name is matched exactly (the trimmed X-User name)."""
    with connect() as conn:
        rows = conn.execute(sql(SELECT_MY_BOOKINGS), (user_name, _time_value(now))).fetchall()
    return [
        {
            "id": row[0],
            "room_id": row[1],
            "room_name": row[2],
            "user": row[3],
            "start": _time_out(row[4]),
            "end": _time_out(row[5]),
        }
        for row in rows
    ]


def cancel_booking(booking_id, user_name, now):
    """Delete the caller's booking if it has not started (BR7.6).

    Otherwise, in the same transaction, say why: BookingNotFound (no row, including one a
    racing cancel removed by now), NotYourBooking, or BookingStarted. A refusal changes nothing.
    """
    with write() as conn:
        values = (booking_id, user_name, _time_value(now))
        if conn.execute(sql(DELETE_MY_BOOKING), values).fetchone() is not None:
            return
        row = conn.execute(sql(SELECT_BOOKING_OWNER), (booking_id,)).fetchone()
    if row is None:
        raise BookingNotFound(booking_id)
    if row[0] != user_name:
        raise NotYourBooking(booking_id)
    raise BookingStarted(booking_id)


# --- Availability (U4) --------------------------------------------------------------------

# One statement answers both "does the room exist" and "its bookings in the day" (NFR1.16):
# the time filter sits in ON, so a room with no booking that day still gives one row (with
# NULL times) and an unknown room gives none. A booking is in the day when it starts before
# the day end and ends after the day start (BR9.4). No user_name is selected (S4.2).
SELECT_DAY_BOOKINGS = """SELECT r.id, b.start_at, b.end_at
    FROM rooms r LEFT JOIN bookings b
    ON b.room_id = r.id AND b.start_at < ? AND b.end_at > ?
    WHERE r.id = ?
    ORDER BY b.start_at, b.id"""
# Rooms with enough seats and no overlapping booking; touching is free (BR10.3-BR10.5).
SELECT_FREE_ROOMS = """SELECT r.id, r.name, r.capacity FROM rooms r
    WHERE r.capacity >= ?
    AND NOT EXISTS (
        SELECT 1 FROM bookings b
        WHERE b.room_id = r.id AND b.start_at < ? AND b.end_at > ?
    )
    ORDER BY r.name_key, r.id"""


def _time_in(value):
    """A stored time as a datetime: SQLite gives YYYY-MM-DDTHH:MM:SS text, PostgreSQL a
    datetime already (U4 R4)."""
    return datetime.fromisoformat(value) if isinstance(value, str) else value


def day_bookings(room_id, day_start, day_end):
    """The room's bookings in [day_start, day_end) as (start, end) datetime pairs in start
    order, unclipped; None when no room has this id (BR9.3, BR9.4). Read path only."""
    values = (_time_value(day_end), _time_value(day_start), room_id)
    with connect() as conn:
        rows = conn.execute(sql(SELECT_DAY_BOOKINGS), values).fetchall()
    if not rows:
        return None
    return [(_time_in(row[1]), _time_in(row[2])) for row in rows if row[1] is not None]


def free_rooms(people, start, end):
    """Rooms that seat `people` and have no booking overlapping [start, end), as
    {id, name, capacity} in room-list order (BR10.3-BR10.5). Read path only."""
    values = (people, _time_value(end), _time_value(start))
    with connect() as conn:
        rows = conn.execute(sql(SELECT_FREE_ROOMS), values).fetchall()
    return [{"id": row[0], "name": row[1], "capacity": row[2]} for row in rows]
