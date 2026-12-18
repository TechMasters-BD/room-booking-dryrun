"""Booking rules (BR4.1-BR4.9, S2.1, S2.3, NFR3.3; U3: BR7.2, BR7.8, S3.3): pure checks, no
database, no framework.

The clock is passed in (`now`), so the rules never read it themselves.
"""

import re
from datetime import datetime, timedelta

# The database's integer range for ids (SQLite INTEGER and PostgreSQL integer alike).
MAX_ID = 2147483647
# ASCII digits only: int() would also take " 5", "+5", "5_0" and non-ASCII digits (S3.3).
ID_TEXT = re.compile(r"[0-9]{1,10}")

NAME_MAX_LENGTH = 100
MAX_DURATION = timedelta(hours=2)
QUARTER_MINUTES = (0, 15, 30, 45)
# Accepted request formats; times are returned as datetime values.
DATE_TIME_FORMATS = ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M")

NAME_REQUIRED = "Your name is required."
NAME_TOO_LONG = f"Your name must be at most {NAME_MAX_LENGTH} characters."
NOT_AN_OBJECT = "Request body must be a JSON object."
ROOM_REQUIRED = "Room must be chosen."
ROOM_NOT_FOUND = "Room not found."
BAD_DATE_TIME = "Start and end must be date-times like 2026-12-21T10:15:00."
QUARTER_HOUR = "Times must be on the quarter hour (:00, :15, :30 or :45)."
END_AFTER_START = "The end must be after the start."
TOO_LONG = "A booking can last at most 2 hours."
IN_THE_PAST = "A booking cannot start in the past."


class CallerNameError(ValueError):
    """X-User is missing, blank or too long; message is the plain English detail (400)."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class BookingInputError(ValueError):
    """A booking body breaks a rule; message is the plain English detail (422)."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class BookingTimeError(BookingInputError):
    """A well-formed body breaks a time rule (BR4.5-BR4.8).

    Kept apart from the shape errors because the room check (404) comes between the two.
    """


class RoomOutOfRange(BookingInputError):
    """room_id is a whole number outside 1 ... MAX_ID, so no room can have it (BR7.8, 404)."""


class BookingIdInvalid(ValueError):
    """The booking id in the path is not ASCII digits in 1 ... MAX_ID (BR7.2, 404)."""


def booking_id(text):
    """The booking id from the path text: ASCII digits only, 1 to MAX_ID (BR7.2, S3.3)."""
    if not isinstance(text, str) or not ID_TEXT.fullmatch(text):
        raise BookingIdInvalid(text)
    value = int(text)
    if not 1 <= value <= MAX_ID:
        raise BookingIdInvalid(text)
    return value


def caller_name(value):
    """The trimmed X-User value, 1 to 100 characters (BR4.1, BR4.2)."""
    if not isinstance(value, str) or not value.strip():
        raise CallerNameError(NAME_REQUIRED)
    name = value.strip()
    if len(name) > NAME_MAX_LENGTH:
        raise CallerNameError(NAME_TOO_LONG)
    return name


def parse_date_time(value):
    """A request date-time in one of DATE_TIME_FORMATS as a datetime (BR4.3).

    Public so the room finder (U4) reads start and end exactly as a booking does."""
    if not isinstance(value, str):
        raise BookingInputError(BAD_DATE_TIME)
    for date_time_format in DATE_TIME_FORMATS:
        try:
            return datetime.strptime(value, date_time_format)
        except ValueError:
            continue
    raise BookingInputError(BAD_DATE_TIME)


def read_booking(body):
    """Check the body's shape (BR4.3) and return (room_id, start, end)."""
    if not isinstance(body, dict):
        raise BookingInputError(NOT_AN_OBJECT)
    room_id = body.get("room_id")
    # bool is a subclass of int in Python, but true/false are not room ids.
    if not isinstance(room_id, int) or isinstance(room_id, bool):
        raise BookingInputError(ROOM_REQUIRED)
    start = parse_date_time(body.get("start"))
    end = parse_date_time(body.get("end"))
    # After the shape checks, so a bad body still answers 422 before the room's 404 (rules.md).
    if not 1 <= room_id <= MAX_ID:
        raise RoomOutOfRange(ROOM_NOT_FOUND)
    return room_id, start, end


def _on_quarter_hour(moment):
    return moment.minute in QUARTER_MINUTES and moment.second == 0


def check_times(start, end, now):
    """The time rules, in order: quarter hour, end after start, 2 hours, not in the past."""
    if not (_on_quarter_hour(start) and _on_quarter_hour(end)):
        raise BookingTimeError(QUARTER_HOUR)
    if end <= start:
        raise BookingTimeError(END_AFTER_START)
    if end - start > MAX_DURATION:
        raise BookingTimeError(TOO_LONG)
    if start < now:
        raise BookingTimeError(IN_THE_PAST)


def clean_booking(body, now):
    """Check a booking body against every rule that needs no database; (room_id, start, end)."""
    room_id, start, end = read_booking(body)
    check_times(start, end, now)
    return room_id, start, end
