"""U3 data: list_bookings_for() and cancel_booking() on a fresh SQLite file per test.

The clock is passed in: NOW is Monday 2026-12-21 14:05, local office time.
"""

import re
import threading
from datetime import datetime, timedelta

import pytest

from roombooker import db

NOW = datetime(2026, 12, 21, 14, 5)
TIME_FORM = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


@pytest.fixture
def atlas(db_path):
    db.migrate()
    return db.create_room("Atlas", "atlas", 8)["id"]


def at(day, hour, minute=0):
    return datetime(2026, 12, day, hour, minute)


def book(room_id, user, start, end):
    return db.create_booking(room_id, user, start, end)["id"]


def ids(listed):
    return [item["id"] for item in listed]


def stored_ids():
    with db.connect() as conn:
        return [row[0] for row in conn.execute("SELECT id FROM bookings ORDER BY id").fetchall()]


# 3. only Sam's own bookings (exact name), earliest start first (BR6.2, BR6.4, AC3.1.1)
def test_lists_only_the_callers_bookings_in_start_order(atlas):
    boreal = db.create_room("Boreal", "boreal", 12)["id"]
    later = book(atlas, "Sam", at(22, 14), at(22, 15))
    earlier = book(boreal, "Sam", at(22, 10), at(22, 11))
    book(atlas, "Alex", at(22, 10), at(22, 11))
    book(boreal, "sam", at(22, 14), at(22, 15))

    listed = db.list_bookings_for("Sam", NOW)

    assert ids(listed) == [earlier, later]
    assert [item["room_name"] for item in listed] == ["Boreal", "Atlas"]


# 4. an in-progress booking is listed; an ended one is not (BR6.3)
def test_lists_in_progress_but_not_ended_bookings(atlas):
    book(atlas, "Sam", at(21, 12), at(21, 13))
    in_progress = book(atlas, "Sam", at(21, 14), at(21, 15))

    assert ids(db.list_bookings_for("Sam", NOW)) == [in_progress]


def test_a_booking_ending_exactly_now_is_not_listed(atlas):
    book(atlas, "Sam", at(21, 13, 5), at(21, 14, 5))

    assert db.list_bookings_for("Sam", NOW) == []


# 5. no bookings -> [] (BR6.5)
def test_no_bookings_lists_nothing(atlas):
    assert db.list_bookings_for("Sam", NOW) == []


# 6. each item has the Booking shape with YYYY-MM-DDTHH:MM:SS times
def test_each_item_has_the_booking_shape(atlas):
    booking_id = book(atlas, "Sam", at(22, 10), at(22, 11, 30))

    assert db.list_bookings_for("Sam", NOW) == [
        {
            "id": booking_id,
            "room_id": atlas,
            "room_name": "Atlas",
            "user": "Sam",
            "start": "2026-12-22T10:00:00",
            "end": "2026-12-22T11:30:00",
        }
    ]


# 7. _time_out: SQLite text unchanged; a PostgreSQL datetime as YYYY-MM-DDTHH:MM:SS (NFR3.5)
def test_time_out_gives_the_api_time_form_for_text_and_datetime():
    assert db._time_out("2026-12-22T10:00:00") == "2026-12-22T10:00:00"
    assert db._time_out(datetime(2026, 12, 22, 9, 15)) == "2026-12-22T09:15:00"
    assert TIME_FORM.fullmatch(db._time_out(datetime(2026, 12, 22, 9, 15, 0, 123)))


# 8. cancelling Sam's upcoming booking deletes it; the slot is free again (BR7.6, NFR1.11)
def test_cancel_deletes_the_booking_and_frees_the_slot(atlas):
    booking_id = book(atlas, "Sam", at(22, 10), at(22, 11))

    db.cancel_booking(booking_id, "Sam", NOW)

    assert stored_ids() == []
    rebooked = book(atlas, "Alex", at(22, 10), at(22, 11))
    assert stored_ids() == [rebooked]


# 9. unknown id -> BookingNotFound; Alex's -> NotYourBooking; started -> BookingStarted;
#    nothing changes on a refusal (BR7.3-BR7.5)
def test_cancel_of_an_unknown_booking_is_not_found(atlas):
    with pytest.raises(db.BookingNotFound):
        db.cancel_booking(999, "Sam", NOW)


def test_cancel_of_someone_elses_booking_is_refused_and_it_stays(atlas):
    alexs = book(atlas, "Alex", at(22, 10), at(22, 11))

    with pytest.raises(db.NotYourBooking):
        db.cancel_booking(alexs, "Sam", NOW)
    with pytest.raises(db.NotYourBooking):
        db.cancel_booking(alexs, "alex", NOW)

    assert stored_ids() == [alexs]


def test_cancel_of_a_started_booking_is_refused_and_it_stays(atlas):
    in_progress = book(atlas, "Sam", at(21, 14), at(21, 15))
    starts_now = book(atlas, "Sam", at(21, 13), at(21, 14))

    with pytest.raises(db.BookingStarted):
        db.cancel_booking(in_progress, "Sam", NOW)
    with pytest.raises(db.BookingStarted):
        db.cancel_booking(starts_now, "Sam", at(21, 13))

    assert stored_ids() == [in_progress, starts_now]


# 10. a name made of SQL is only a value (S3.1)
def test_a_name_made_of_sql_lists_nothing_and_the_table_still_answers(atlas):
    booking_id = book(atlas, "Sam", at(22, 10), at(22, 11))

    assert db.list_bookings_for("'; DROP TABLE bookings; --", NOW) == []
    assert ids(db.list_bookings_for("Sam", NOW)) == [booking_id]


# 11. two threads cancel one booking at once, 20 rounds: one cancel and one BookingNotFound,
#     never "database is locked" (BR7.7, S3.4)
def test_two_cancels_at_once_give_one_cancel_and_one_not_found(atlas):
    for round_number in range(20):
        start = at(22, 0) + timedelta(hours=round_number)
        booking_id = book(atlas, "Sam", start, start + timedelta(hours=1))
        barrier = threading.Barrier(2)
        outcomes = []
        threads = [
            threading.Thread(target=cancel_together, args=(barrier, outcomes, booking_id))
            for _ in range(2)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        assert sorted(outcomes) == ["BookingNotFound", "cancelled"], f"round {round_number}"
    assert stored_ids() == []


def cancel_together(barrier, outcomes, booking_id):
    barrier.wait()
    try:
        db.cancel_booking(booking_id, "Sam", NOW)
        outcomes.append("cancelled")
    except db.BookingNotFound:
        outcomes.append("BookingNotFound")
    except Exception as error:  # anything else fails the round with its own text
        outcomes.append(f"{type(error).__name__}: {error}")
