"""POST /api/bookings through the httpx test client, with the API clock fixed."""

import logging
import re
import threading
from datetime import datetime, timedelta

import pytest

from roombooker import api

# Monday 2026-12-21 14:05, local office time.
NOW = datetime(2026, 12, 21, 14, 5)

NAME_REQUIRED = "Your name is required."
NAME_TOO_LONG = "Your name must be at most 100 characters."
NOT_AN_OBJECT = "Request body must be a JSON object."
BAD_DATE_TIME = "Start and end must be date-times like 2026-12-21T10:15:00."
ROOM_NOT_FOUND = "Room not found."
QUARTER_HOUR = "Times must be on the quarter hour (:00, :15, :30 or :45)."
END_AFTER_START = "The end must be after the start."
TOO_LONG = "A booking can last at most 2 hours."
IN_THE_PAST = "A booking cannot start in the past."
ALREADY_BOOKED = "That room is already booked at that time."


@pytest.fixture
def booking_client(client, monkeypatch):
    monkeypatch.setattr(api, "now", lambda: NOW)
    return client


def add_room(client, name="Atlas", capacity=8):
    return client.post("/api/rooms", json={"name": name, "capacity": capacity}).json()["id"]


def book(client, room_id, start="2026-12-22T10:00:00", end="2026-12-22T11:00:00", user="Sam"):
    headers = {} if user is None else {"X-User": user}
    return client.post(
        "/api/bookings", json={"room_id": room_id, "start": start, "end": end}, headers=headers
    )


# 19. a valid booking -> 201 with the full booking (AC2.1.1, BR4.12)
def test_valid_booking_answers_201_with_the_booking(booking_client):
    room_id = add_room(booking_client)

    response = book(booking_client, room_id, user="  Sam ")

    assert response.status_code == 201
    booking = response.json()
    assert isinstance(booking["id"], int)
    assert booking == {
        "id": booking["id"],
        "room_id": room_id,
        "room_name": "Atlas",
        "user": "Sam",
        "start": "2026-12-22T10:00:00",
        "end": "2026-12-22T11:00:00",
    }


def test_times_without_seconds_are_answered_with_seconds(booking_client):
    room_id = add_room(booking_client)

    response = book(booking_client, room_id, start="2026-12-22T10:00", end="2026-12-22T11:00")

    assert response.status_code == 201
    assert (response.json()["start"], response.json()["end"]) == (
        "2026-12-22T10:00:00",
        "2026-12-22T11:00:00",
    )


# 20. no X-User, blank, 101 characters -> 400 (AC2.1.2, BR4.1, BR4.2)
@pytest.mark.parametrize(
    "user, detail", [(None, NAME_REQUIRED), ("   ", NAME_REQUIRED), ("x" * 101, NAME_TOO_LONG)]
)
def test_caller_name_problems_answer_400(booking_client, user, detail):
    room_id = add_room(booking_client)

    response = book(booking_client, room_id, user=user)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}


# 21. room 999 -> 404 "Room not found." (AC2.1.3)
def test_unknown_room_answers_404(booking_client):
    response = book(booking_client, 999)

    assert response.status_code == 404
    assert response.json() == {"detail": ROOM_NOT_FOUND}


# 22. a list body and a bad date -> 422 (BR4.3)
def test_bad_body_answers_422(booking_client):
    room_id = add_room(booking_client)

    as_list = booking_client.post("/api/bookings", json=[1, 2], headers={"X-User": "Sam"})
    not_json = booking_client.post(
        "/api/bookings",
        content="not json",
        headers={"X-User": "Sam", "Content-Type": "application/json"},
    )
    bad_date = book(booking_client, room_id, start="2026-02-30T10:00:00")

    assert (as_list.status_code, as_list.json()) == (422, {"detail": NOT_AN_OBJECT})
    assert (not_json.status_code, not_json.json()) == (422, {"detail": NOT_AN_OBJECT})
    assert (bad_date.status_code, bad_date.json()) == (422, {"detail": BAD_DATE_TIME})


# 23. 10:10 start, end before start, 2h15m, past start -> 422 each (AC2.2.1-AC2.2.4)
@pytest.mark.parametrize(
    "start, end, detail",
    [
        ("2026-12-22T10:10:00", "2026-12-22T11:00:00", QUARTER_HOUR),
        ("2026-12-22T11:00:00", "2026-12-22T10:00:00", END_AFTER_START),
        ("2026-12-22T10:00:00", "2026-12-22T12:15:00", TOO_LONG),
        ("2026-12-21T14:00:00", "2026-12-21T15:00:00", IN_THE_PAST),
    ],
)
def test_time_rules_answer_422(booking_client, start, end, detail):
    room_id = add_room(booking_client)

    response = book(booking_client, room_id, start=start, end=end)

    assert response.status_code == 422
    assert response.json() == {"detail": detail}


# 24. overlap -> 409; touching -> 201; another room -> 201 (AC2.3.1-AC2.3.3)
def test_overlap_answers_409_and_touching_or_other_room_is_201(booking_client):
    atlas = add_room(booking_client, "Atlas")
    boreal = add_room(booking_client, "Boreal", 12)
    assert book(booking_client, atlas).status_code == 201

    overlap = book(booking_client, atlas, start="2026-12-22T10:30:00", end="2026-12-22T11:30:00")
    touching = book(booking_client, atlas, start="2026-12-22T11:00:00", end="2026-12-22T12:00:00")
    other_room = book(booking_client, boreal)

    assert overlap.status_code == 409
    assert overlap.json() == {"detail": ALREADY_BOOKED}
    assert touching.status_code == 201
    assert other_room.status_code == 201


# 25. check order: name before body; body before room; room before time rules (rules.md)
def test_checks_answer_in_the_rules_order(booking_client):
    no_name_bad_body = booking_client.post("/api/bookings", json=[1])
    bad_body_unknown_room = book(booking_client, 999, start="tomorrow")
    unknown_room_bad_time = book(booking_client, 999, start="2026-12-22T10:10:00")

    assert (no_name_bad_body.status_code, no_name_bad_body.json()) == (
        400,
        {"detail": NAME_REQUIRED},
    )
    assert (bad_body_unknown_room.status_code, bad_body_unknown_room.json()) == (
        422,
        {"detail": BAD_DATE_TIME},
    )
    assert (unknown_room_bad_time.status_code, unknown_room_bad_time.json()) == (
        404,
        {"detail": ROOM_NOT_FOUND},
    )


# 26. two threads posting overlapping bookings, 20 rounds: one 201 and one 409 each round,
#     never 500 (NFR1.4, AC2.3.4)
def test_concurrent_overlapping_requests_answer_one_201_and_one_409(booking_client):
    room_id = add_room(booking_client)

    for round_number in range(20):
        start = datetime(2026, 12, 22, 0, 0) + timedelta(hours=round_number)
        half_past = start + timedelta(minutes=30)
        slots = [(start, start + timedelta(hours=1)), (half_past, half_past + timedelta(hours=1))]
        barrier = threading.Barrier(2)
        statuses = []
        threads = [
            threading.Thread(
                target=post_together,
                args=(barrier, statuses, booking_client, room_id, slot),
            )
            for slot in slots
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        assert sorted(statuses) == [201, 409], f"round {round_number}: {statuses}"


def post_together(barrier, statuses, client, room_id, slot):
    start, end = (moment.isoformat(timespec="seconds") for moment in slot)
    barrier.wait()
    statuses.append(book(client, room_id, start=start, end=end).status_code)


# 27. the request log line for a 409 has no name and no body (O2.1, O2.2)
def test_request_log_for_a_409_has_no_name_and_no_body(booking_client, caplog):
    room_id = add_room(booking_client)
    book(booking_client, room_id)
    caplog.set_level(logging.INFO, logger="roombooker")

    response = book(
        booking_client,
        room_id,
        start="2026-12-22T10:30:00",
        end="2026-12-22T11:30:00",
        user="Zebediah Quill",
    )

    assert response.status_code == 409
    messages = [record.getMessage() for record in caplog.records]
    assert any(re.fullmatch(r"POST /api/bookings 409 \d+ms", message) for message in messages)
    assert "Zebediah" not in caplog.text
    assert "10:30" not in caplog.text
    assert "room_id" not in caplog.text


# U3 regression: a room id outside 1 ... 2147483647 -> 404 "Room not found.", never 500
# (NFR1.12, BR7.8)
@pytest.mark.parametrize("room_id", [2**70, 0])
def test_room_id_out_of_range_answers_404(booking_client, room_id):
    response = book(booking_client, room_id)

    assert response.status_code == 404
    assert response.json() == {"detail": ROOM_NOT_FOUND}
