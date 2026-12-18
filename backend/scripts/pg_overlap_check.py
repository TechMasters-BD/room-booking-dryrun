"""Hand check of the no-overlap guard on PostgreSQL (U2 NFR1.4, NFR1.6; run by hand in U5).

Usage, from backend/ (needs `pip install -e '.[postgres]'`):

    DATABASE_URL=postgresql://... .venv/bin/python scripts/pg_overlap_check.py

It runs db.migrate(), creates one room named "pg-check-<time>", checks that a direct
overlapping insert is refused, runs 20 rounds of two threads booking overlapping slots at the
same moment, then (U3) 20 rounds of two threads cancelling one fresh future booking at the
same moment and a check that list_bookings_for returns YYYY-MM-DDTHH:MM:SS times, then
(U4) a day-view check (a booking 23:00 -> 00:30 seen from the next day as booked 00:00-00:30
in the API time form) and a finder check (a booking that only touches the search time still
lists the room), then (Performance Validation) 50 rounds of 4 threads booking the very same slot
at the same moment (one booked, the rest refused as an overlap, never a deadlock), then deletes
only the room and bookings it created. It prints PASS, or FAIL with
the check that failed, and exits 0 or 1. It talks to the database only through roombooker.db.
Not part of `make verify`.
"""

import os
import re
import sys
import threading
from datetime import datetime, timedelta

from roombooker import availability, db

ROUNDS = 20
DIRECT_INSERT = "INSERT INTO bookings (room_id, user_name, start_at, end_at) VALUES (?, ?, ?, ?)"
DELETE_BOOKINGS = "DELETE FROM bookings WHERE room_id = ?"
DELETE_ROOM = "DELETE FROM rooms WHERE id = ?"
TIME_FORM = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


class CheckFailed(Exception):
    """One check did not hold; the message names it."""


def check_direct_insert_is_refused(room_id, start):
    db.create_booking(room_id, "pg-check", start, start + timedelta(hours=1))
    overlapping = (room_id, "pg-check", start + timedelta(minutes=30), start + timedelta(hours=1))
    try:
        with db.connect() as conn:
            conn.execute(db.sql(DIRECT_INSERT), overlapping)
    except Exception as error:
        if db._is_overlap(error):
            return
        message = f"direct overlapping insert failed with the wrong error: {error!r}"
        raise CheckFailed(message) from error
    raise CheckFailed("direct overlapping insert was accepted")


def book_together(barrier, outcomes, room_id, start, end):
    barrier.wait()
    try:
        db.create_booking(room_id, "pg-check", start, end)
        outcomes.append("booked")
    except db.BookingOverlap:
        outcomes.append("overlap")
    except Exception as error:
        outcomes.append(repr(error))


def check_concurrent_bookings(room_id, first_start):
    for round_number in range(ROUNDS):
        start = first_start + timedelta(hours=round_number)
        half_past = start + timedelta(minutes=30)
        slots = [(start, start + timedelta(hours=1)), (half_past, half_past + timedelta(hours=1))]
        barrier = threading.Barrier(2)
        outcomes = []
        threads = [
            threading.Thread(target=book_together, args=(barrier, outcomes, room_id, *slot))
            for slot in slots
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if sorted(outcomes) != ["booked", "overlap"]:
            raise CheckFailed(f"concurrency round {round_number}: {outcomes}")


SAME_SLOT_ROUNDS = 50
SAME_SLOT_BOOKERS = 4


def check_same_slot_bookings(room_id, first_start):
    """Performance Validation: several people ask for the very same slot at the same moment.
    Exactly one is booked and every other one gets BookingOverlap (409), never another error
    such as a deadlock (NFR1.4: "every other request gets 409, never 500")."""
    for round_number in range(SAME_SLOT_ROUNDS):
        start = first_start + timedelta(hours=round_number)
        barrier = threading.Barrier(SAME_SLOT_BOOKERS)
        outcomes = []
        threads = [
            threading.Thread(
                target=book_together,
                args=(barrier, outcomes, room_id, start, start + timedelta(hours=1)),
            )
            for _ in range(SAME_SLOT_BOOKERS)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if sorted(outcomes) != ["booked"] + ["overlap"] * (SAME_SLOT_BOOKERS - 1):
            raise CheckFailed(f"same-slot round {round_number}: {outcomes}")


def cancel_together(barrier, outcomes, booking_id, now):
    barrier.wait()
    try:
        db.cancel_booking(booking_id, "pg-check", now)
        outcomes.append("cancelled")
    except db.BookingNotFound:
        outcomes.append("not found")
    except Exception as error:
        outcomes.append(repr(error))


def check_concurrent_cancels(room_id, first_start):
    """U3 (BR7.7, S3.4): two threads cancel one fresh future booking at the same moment;
    exactly one cancels and the other gets BookingNotFound. The only proof on PostgreSQL."""
    now = datetime.now()
    for round_number in range(ROUNDS):
        start = first_start + timedelta(hours=round_number)
        booking_id = db.create_booking(room_id, "pg-check", start, start + timedelta(hours=1))["id"]
        barrier = threading.Barrier(2)
        outcomes = []
        threads = [
            threading.Thread(target=cancel_together, args=(barrier, outcomes, booking_id, now))
            for _ in range(2)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if sorted(outcomes) != ["cancelled", "not found"]:
            raise CheckFailed(f"cancel round {round_number}: {outcomes}")


def check_list_time_form(room_id, start):
    """U3 (NFR3.5): list_bookings_for gives times as YYYY-MM-DDTHH:MM:SS on PostgreSQL too."""
    booking = db.create_booking(room_id, "pg-check", start, start + timedelta(minutes=45))
    listed = [item for item in db.list_bookings_for("pg-check", datetime.now())
              if item["id"] == booking["id"]]
    expected = [(booking["start"], booking["end"])]
    if [(item["start"], item["end"]) for item in listed] != expected:
        raise CheckFailed(f"list times: expected {expected}, got {listed}")
    for item in listed:
        if not all(TIME_FORM.fullmatch(item[key]) for key in ("start", "end")):
            raise CheckFailed(f"list times are not YYYY-MM-DDTHH:MM:SS: {item}")


def check_day_view_clipping(room_id, day):
    """U4 (NFR5.13, AC4.1.3): a booking 23:00 -> 00:30 seen from the next day is booked
    00:00-00:30 then free to 24:00, with times in the API form YYYY-MM-DDTHH:MM:SS."""
    db.create_booking(room_id, "pg-check", day + timedelta(hours=23), day + timedelta(hours=24.5))
    next_day = day + timedelta(days=1)
    day_start, day_end = availability.day_window(next_day.date().isoformat())
    found = db.day_bookings(room_id, day_start, day_end)
    if found is None:
        raise CheckFailed("day view: the room was not found")
    slots = availability.day_slots(found, day_start, day_end)
    start_text = day_start.isoformat()
    expected = [
        {"start": start_text, "end": f"{start_text[:10]}T00:30:00", "status": "booked"},
        {"start": f"{start_text[:10]}T00:30:00", "end": day_end.isoformat(), "status": "free"},
    ]
    if slots != expected:
        raise CheckFailed(f"day view: expected {expected}, got {slots}")


def check_finder_touching(room_id, day):
    """U4 (NFR5.13, BR10.4): a booking that only touches the searched time leaves the room
    listed; one that overlaps it does not."""
    db.create_booking(room_id, "pg-check", day + timedelta(hours=10), day + timedelta(hours=11))
    touching = db.free_rooms(1, day + timedelta(hours=11), day + timedelta(hours=12))
    if room_id not in [room["id"] for room in touching]:
        raise CheckFailed("finder: a room whose booking only touches the search was not listed")
    overlapping = db.free_rooms(1, day + timedelta(hours=10, minutes=30), day + timedelta(hours=11))
    if room_id in [room["id"] for room in overlapping]:
        raise CheckFailed("finder: a room with an overlapping booking was listed")


def clean_up(room_id):
    with db.connect() as conn:
        conn.execute(db.sql(DELETE_BOOKINGS), (room_id,))
        conn.execute(db.sql(DELETE_ROOM), (room_id,))


def main():
    if not os.environ.get("DATABASE_URL", "").startswith("postgresql://"):
        print("FAIL: set DATABASE_URL to a postgresql:// URL; this check is for PostgreSQL only.")
        return 1
    db.migrate()
    name = f"pg-check-{datetime.now():%Y%m%d%H%M%S}"
    room_id = db.create_room(name, name, 1)["id"]
    try:
        # Far from any real booking; the room is new anyway.
        day = datetime(2099, 1, 1, 0, 0)
        check_direct_insert_is_refused(room_id, day)
        check_concurrent_bookings(room_id, day + timedelta(days=1))
        check_concurrent_cancels(room_id, day + timedelta(days=2))
        check_list_time_form(room_id, day + timedelta(days=3))
        check_day_view_clipping(room_id, day + timedelta(days=4))
        check_finder_touching(room_id, day + timedelta(days=7))
        check_same_slot_bookings(room_id, day + timedelta(days=10))
    except CheckFailed as failure:
        print(f"FAIL: {failure}")
        return 1
    finally:
        clean_up(room_id)
    print(
        "PASS: direct overlapping insert refused; 20 concurrency rounds left one booking each; "
        "20 double-cancel rounds cancelled once each; list times are YYYY-MM-DDTHH:MM:SS; "
        "day view clips a booking from the day before to 00:00; finder lists a room whose "
        "booking only touches the search; 50 same-slot rounds of 4 bookers left one booking "
        "each and refused the rest with an overlap"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
