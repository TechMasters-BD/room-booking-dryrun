"""Availability rules (U4: BR9.1-BR9.7, BR10.1, S4.3, NFR3.6, NFR3.7): pure checks and the
day's slot list, no database, no framework, no clock.

Times are naive local office time, so every day runs 24 hours of wall clock, including the
days the clocks change.
"""

import re
from datetime import date, datetime, time, timedelta

from roombooker.bookings import ID_TEXT, MAX_ID

DAY_FORMAT = "Date must be like 2026-12-21."
# ASCII digits only ([0-9], not \d), so other scripts' digits never reach int().
DATE_TEXT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
ONE_DAY = timedelta(days=1)

FREE = "free"
BOOKED = "booked"


class InputError(ValueError):
    """A query value breaks a rule; message is the plain English detail."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def whole_number(text):
    """1 to 10 ASCII digits with a value from 1 to MAX_ID as an int, else None (BR9.1, BR10.1).

    Each caller maps None to its own answer (a room id: 404; people: 422).
    """
    if not isinstance(text, str) or not ID_TEXT.fullmatch(text):
        return None
    value = int(text)
    return value if 1 <= value <= MAX_ID else None


def day_window(date_text):
    """(day start, next day start) for a YYYY-MM-DD date whose next day exists (BR9.2, BR9.4)."""
    if not isinstance(date_text, str) or not DATE_TEXT.fullmatch(date_text):
        raise InputError(DAY_FORMAT)
    year, month, day = (int(part) for part in date_text.split("-"))
    try:
        day_start = datetime.combine(date(year, month, day), time())
        return day_start, day_start + ONE_DAY
    except (ValueError, OverflowError):
        # Not a real date, or the last date there is (no next day).
        raise InputError(DAY_FORMAT) from None


def _time_text(moment):
    return moment.isoformat(timespec="seconds")  # always YYYY-MM-DDTHH:MM:SS


def _slot(start, end, status):
    return {"start": _time_text(start), "end": _time_text(end), "status": status}


def day_slots(bookings, day_start, day_end):
    """The day as slots in time order (BR9.5-BR9.7).

    bookings: (start, end) datetime pairs in start order that overlap the day. Each becomes
    its own booked slot, clipped to the day (touching bookings stay separate rows); every gap
    longer than zero becomes a free slot. No name is ever part of a slot (BR9.8).
    """
    slots = []
    cursor = day_start
    for start, end in bookings:
        start, end = max(start, day_start), min(end, day_end)
        if end <= start:
            continue  # only touches the day
        if start > cursor:
            slots.append(_slot(cursor, start, FREE))
        slots.append(_slot(start, end, BOOKED))
        cursor = max(cursor, end)
    if cursor < day_end:
        slots.append(_slot(cursor, day_end, FREE))
    return slots
