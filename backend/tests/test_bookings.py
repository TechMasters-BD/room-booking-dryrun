"""Booking rules (pure): the caller's name and the booking body, with a fixed clock."""

from datetime import datetime

import pytest

from roombooker import bookings

# Monday 2026-12-21 14:05, local office time.
NOW = datetime(2026, 12, 21, 14, 5)

NAME_REQUIRED = "Your name is required."
NAME_TOO_LONG = "Your name must be at most 100 characters."
NOT_AN_OBJECT = "Request body must be a JSON object."
ROOM_REQUIRED = "Room must be chosen."
BAD_DATE_TIME = "Start and end must be date-times like 2026-12-21T10:15:00."
QUARTER_HOUR = "Times must be on the quarter hour (:00, :15, :30 or :45)."
END_AFTER_START = "The end must be after the start."
TOO_LONG = "A booking can last at most 2 hours."
IN_THE_PAST = "A booking cannot start in the past."


def body(start="2026-12-22T10:00:00", end="2026-12-22T11:00:00", room_id=1):
    return {"room_id": room_id, "start": start, "end": end}


def refused(value, now=NOW):
    with pytest.raises(bookings.BookingInputError) as caught:
        bookings.clean_booking(value, now)
    return caught.value.message


# 1. caller_name: missing, blank, spaces only -> required; 101 characters -> too long;
#    "  Sam  " -> "Sam"; 100 characters accepted (BR4.1, BR4.2, S2.1)
@pytest.mark.parametrize("value", [None, "", "   "])
def test_caller_name_is_required(value):
    with pytest.raises(bookings.CallerNameError) as caught:
        bookings.caller_name(value)
    assert caught.value.message == NAME_REQUIRED


def test_caller_name_longer_than_100_characters_is_refused():
    with pytest.raises(bookings.CallerNameError) as caught:
        bookings.caller_name("x" * 101)
    assert caught.value.message == NAME_TOO_LONG


def test_caller_name_is_trimmed_and_100_characters_is_accepted():
    assert bookings.caller_name("  Sam  ") == "Sam"
    assert bookings.caller_name("y" * 100) == "y" * 100
    assert bookings.caller_name("  " + "z" * 100 + " ") == "z" * 100


# 2. body shape (BR4.3, S2.3)
def test_body_must_be_a_json_object():
    assert refused([1, 2]) == NOT_AN_OBJECT
    assert refused("Atlas") == NOT_AN_OBJECT


@pytest.mark.parametrize("room_id", [None, "1", True, 1.5])
def test_room_must_be_a_whole_number(room_id):
    value = body(room_id=room_id)
    if room_id is None:
        del value["room_id"]
    assert refused(value) == ROOM_REQUIRED


@pytest.mark.parametrize(
    "start", [None, "2026-02-30T10:00:00", "tomorrow", 1766397600, "2026-12-22 10:00:00"]
)
def test_start_must_be_a_real_date_time(start):
    value = body(start=start)
    if start is None:
        del value["start"]
    assert refused(value) == BAD_DATE_TIME


def test_end_must_be_a_real_date_time():
    assert refused(body(end="2026-12-22T25:00:00")) == BAD_DATE_TIME
    value = body()
    del value["end"]
    assert refused(value) == BAD_DATE_TIME


# 3. "10:00" and "10:00:00" both come back as 2026-12-22T10:00:00 (NFR3.3)
@pytest.mark.parametrize("start, end", [("10:00", "11:00"), ("10:00:00", "11:00:00")])
def test_times_with_or_without_seconds_come_back_the_same(start, end):
    room_id, start_at, end_at = bookings.clean_booking(
        body(start=f"2026-12-22T{start}", end=f"2026-12-22T{end}"), NOW
    )

    assert room_id == 1
    assert start_at == datetime(2026, 12, 22, 10, 0)
    assert end_at == datetime(2026, 12, 22, 11, 0)
    assert start_at.isoformat(timespec="seconds") == "2026-12-22T10:00:00"


# 4. 10:10 refused, 10:15 accepted, 10:15:30 refused (BR4.5, AC2.2.1)
def test_times_must_be_on_the_quarter_hour():
    assert refused(body(start="2026-12-22T10:10:00")) == QUARTER_HOUR
    assert refused(body(start="2026-12-22T10:15:30")) == QUARTER_HOUR
    assert refused(body(end="2026-12-22T11:10:00")) == QUARTER_HOUR
    assert bookings.clean_booking(body(start="2026-12-22T10:15:00"), NOW)[1] == datetime(
        2026, 12, 22, 10, 15
    )


# 5. end equal to or before start refused (BR4.6, AC2.2.3)
@pytest.mark.parametrize("end", ["2026-12-22T10:00:00", "2026-12-22T09:00:00"])
def test_end_must_be_after_start(end):
    assert refused(body(end=end)) == END_AFTER_START


# 6. 10:00-12:00 accepted, 10:00-12:15 refused (BR4.7, AC2.2.2)
def test_a_booking_lasts_at_most_two_hours():
    assert bookings.clean_booking(body(end="2026-12-22T12:00:00"), NOW)[2] == datetime(
        2026, 12, 22, 12, 0
    )
    assert refused(body(end="2026-12-22T12:15:00")) == TOO_LONG


# 7. at 14:05 today, 14:00 refused and 14:15 accepted (BR4.8, AC2.2.4)
def test_a_booking_cannot_start_in_the_past():
    assert refused(body(start="2026-12-21T14:00:00", end="2026-12-21T15:00:00")) == IN_THE_PAST
    accepted = bookings.clean_booking(
        body(start="2026-12-21T14:15:00", end="2026-12-21T15:15:00"), NOW
    )
    assert accepted[1] == datetime(2026, 12, 21, 14, 15)


def test_the_past_check_uses_the_clock_it_is_given():
    later = datetime(2026, 12, 22, 10, 30)
    assert refused(body(), now=later) == IN_THE_PAST


# 8. Sunday 06:00-07:00 accepted; 23:00-00:30 next day accepted (BR4.9, AC2.1.4, AC2.1.5)
def test_any_day_and_across_midnight_are_allowed():
    sunday = bookings.clean_booking(
        body(start="2026-12-27T06:00:00", end="2026-12-27T07:00:00"), NOW
    )
    overnight = bookings.clean_booking(
        body(start="2026-12-22T23:00:00", end="2026-12-23T00:30:00"), NOW
    )

    assert sunday[1:] == (datetime(2026, 12, 27, 6, 0), datetime(2026, 12, 27, 7, 0))
    assert overnight[1:] == (datetime(2026, 12, 22, 23, 0), datetime(2026, 12, 23, 0, 30))


def test_rules_are_checked_in_order():
    # quarter hour before end-after-start before two hours before the past
    assert refused(body(start="2026-12-20T10:10:00", end="2026-12-20T09:00:00")) == QUARTER_HOUR
    assert refused(body(start="2026-12-20T10:00:00", end="2026-12-20T09:00:00")) == END_AFTER_START
    assert refused(body(start="2026-12-20T10:00:00", end="2026-12-20T13:00:00")) == TOO_LONG
    # a bad room comes before a bad time
    assert refused(body(room_id="x", start="later")) == ROOM_REQUIRED
