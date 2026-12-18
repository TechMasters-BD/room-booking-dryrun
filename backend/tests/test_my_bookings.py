"""U3 pure rules: the booking id in the path (BR7.2, S3.3) and the room id range (BR7.8)."""

import pytest

from roombooker import bookings


def body(room_id):
    return {"room_id": room_id, "start": "2026-12-22T10:00:00", "end": "2026-12-22T11:00:00"}


# 1. booking_id: ASCII digits only, 1 to 2147483647 (BR7.2, S3.3)
@pytest.mark.parametrize("text, expected", [("5", 5), ("2147483647", 2147483647)])
def test_booking_id_accepts_whole_numbers_in_range(text, expected):
    assert bookings.booking_id(text) == expected


@pytest.mark.parametrize(
    "text",
    ["0", "2147483648", " 5", "+5", "5_0", "٥", "abc", "", "12345678901"],
)
def test_booking_id_refuses_anything_else(text):
    with pytest.raises(bookings.BookingIdInvalid):
        bookings.booking_id(text)


# 2. read_booking refuses a room id outside 1 ... 2147483647 with RoomOutOfRange (BR7.8)
@pytest.mark.parametrize("room_id", [0, 2**70])
def test_room_id_out_of_range_is_refused(room_id):
    with pytest.raises(bookings.RoomOutOfRange) as caught:
        bookings.read_booking(body(room_id))

    assert isinstance(caught.value, bookings.BookingInputError)


def test_room_id_at_the_top_of_the_range_is_read():
    assert bookings.read_booking(body(2147483647))[0] == 2147483647
