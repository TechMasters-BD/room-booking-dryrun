"""U4 pure parts: day_window, whole_number and day_slots (availability.py), and the public
date-time parse in bookings.py. No database, no clock."""

import re
from datetime import datetime, timedelta
from itertools import pairwise

import pytest

from roombooker import availability, bookings

DATE_MESSAGE = "Date must be like 2026-12-21."
TIME_FORM = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


def at(day, hour, minute=0, month=12, year=2026):
    return datetime(year, month, day, hour, minute)


def window(date_text):
    return availability.day_window(date_text)


def slots_for(date_text, pairs):
    day_start, day_end = window(date_text)
    return availability.day_slots(pairs, day_start, day_end)


def short(slots):
    """Slots as (start HH:MM, end HH:MM or 24:00, status) for readable expectations."""
    result = []
    for slot in slots:
        end = "24:00" if slot["end"].endswith("T00:00:00") else slot["end"][11:16]
        result.append((slot["start"][11:16], end, slot["status"]))
    return result


# 1. one booking 10:00-11:00 -> free, booked, free (AC4.1.1); none -> one free slot (AC4.1.2);
#    a booking from 23:00 the day before to 00:30 -> booked 00:00-00:30, then free (AC4.1.3)
def test_one_booking_gives_free_booked_free():
    slots = slots_for("2026-12-21", [(at(21, 10), at(21, 11))])

    assert slots == [
        {"start": "2026-12-21T00:00:00", "end": "2026-12-21T10:00:00", "status": "free"},
        {"start": "2026-12-21T10:00:00", "end": "2026-12-21T11:00:00", "status": "booked"},
        {"start": "2026-12-21T11:00:00", "end": "2026-12-22T00:00:00", "status": "free"},
    ]


def test_no_bookings_gives_one_free_slot_for_the_whole_day():
    assert slots_for("2026-12-21", []) == [
        {"start": "2026-12-21T00:00:00", "end": "2026-12-22T00:00:00", "status": "free"},
    ]


def test_a_booking_from_the_day_before_is_clipped_to_midnight():
    slots = slots_for("2026-12-21", [(at(20, 23), at(21, 0, 30))])

    assert short(slots) == [("00:00", "00:30", "booked"), ("00:30", "24:00", "free")]


# 2. touching bookings stay two booked rows (Q1 = A); a booking ending at 00:00 of the day is
#    not in it; a booking into the next day is clipped to 24:00
def test_touching_bookings_stay_two_booked_rows():
    slots = slots_for("2026-12-21", [(at(21, 10), at(21, 11)), (at(21, 11), at(21, 12))])

    assert short(slots) == [
        ("00:00", "10:00", "free"),
        ("10:00", "11:00", "booked"),
        ("11:00", "12:00", "booked"),
        ("12:00", "24:00", "free"),
    ]


def test_a_booking_ending_at_the_day_start_is_not_in_the_day():
    assert short(slots_for("2026-12-21", [(at(20, 22), at(21, 0))])) == [
        ("00:00", "24:00", "free"),
    ]


def test_a_booking_into_the_next_day_is_clipped_to_24_00():
    slots = slots_for("2026-12-21", [(at(21, 23), at(22, 0, 30))])

    assert short(slots) == [("00:00", "23:00", "free"), ("23:00", "24:00", "booked")]
    assert slots[-1]["end"] == "2026-12-22T00:00:00"


# 3. 96 quarter-hour bookings fill the day: 96 booked rows, no free row (NFR5.12)
def test_96_quarter_hour_bookings_fill_the_day():
    day_start, _ = window("2026-12-21")
    quarter = timedelta(minutes=15)
    pairs = [(day_start + quarter * n, day_start + quarter * (n + 1)) for n in range(96)]

    slots = slots_for("2026-12-21", pairs)

    assert len(slots) == 96
    assert {slot["status"] for slot in slots} == {"booked"}


# 4. every slot time is YYYY-MM-DDTHH:MM:SS; the slots cover the day with no gap or overlap
def test_slot_times_are_in_the_api_form_and_cover_the_day():
    slots = slots_for("2026-12-21", [(at(21, 9, 15), at(21, 10)), (at(21, 14), at(21, 15, 45))])

    for slot in slots:
        assert TIME_FORM.fullmatch(slot["start"]) and TIME_FORM.fullmatch(slot["end"])
        assert set(slot) == {"start", "end", "status"}
    assert slots[0]["start"] == "2026-12-21T00:00:00"
    assert slots[-1]["end"] == "2026-12-22T00:00:00"
    for before, after in pairwise(slots):
        assert before["end"] == after["start"]


# 5. day_window: a real YYYY-MM-DD gives its 00:00 and the next day's 00:00; anything else is
#    refused with the date message; clock-change days are 24 hours too (NFR3.7)
def test_day_window_gives_the_day_start_and_the_next_day_start():
    assert window("2026-12-21") == (at(21, 0), at(22, 0))


@pytest.mark.parametrize(
    "date_text",
    ["2026-02-30", "2026-12-1", "٢٠٢٦-12-21", "9999-12-31", "", None, "2026-12-21T00:00"],
)
def test_day_window_refuses_a_bad_date(date_text):
    with pytest.raises(availability.InputError) as refusal:
        window(date_text)

    assert refusal.value.message == DATE_MESSAGE


@pytest.mark.parametrize("date_text", ["2027-03-28", "2027-10-31"])
def test_clock_change_days_are_24_hours(date_text):
    day_start, day_end = window(date_text)

    assert day_end - day_start == timedelta(hours=24)
    assert short(slots_for(date_text, [])) == [("00:00", "24:00", "free")]


# 6. whole_number: 1-10 ASCII digits with a value from 1 to 2147483647, else None
def test_whole_number_reads_ascii_digits():
    assert availability.whole_number("8") == 8
    assert availability.whole_number("2147483647") == 2147483647


@pytest.mark.parametrize(
    "text",
    ["0", "2147483648", "+5", " 5", "5_0", "٥", "abc", "", None, "12345678901"],
)
def test_whole_number_refuses_anything_else(text):
    assert availability.whole_number(text) is None


# 7. bookings.parse_date_time is public and behaves as U2's parse did
def test_parse_date_time_is_public_and_unchanged():
    assert bookings.parse_date_time("2026-12-21T10:15:00") == at(21, 10, 15)
    assert bookings.parse_date_time("2026-12-21T10:15") == at(21, 10, 15)
    for bad in ("2026-12-21 10:15", "tomorrow", None, 5):
        with pytest.raises(bookings.BookingInputError) as refusal:
            bookings.parse_date_time(bad)
        assert refusal.value.message == bookings.BAD_DATE_TIME
