"""GET /api/bookings/mine and DELETE /api/bookings/{booking_id} through the httpx test client,
with the API clock fixed at Monday 2026-12-21 14:05."""

import logging
import re
from datetime import datetime

import pytest

from roombooker import api, db

NOW = datetime(2026, 12, 21, 14, 5)

NAME_REQUIRED = "Your name is required."
NOT_YOURS = "You can only cancel your own bookings."
BOOKING_NOT_FOUND = "Booking not found."
ALREADY_STARTED = "This booking has already started."


@pytest.fixture
def my_client(client, monkeypatch):
    monkeypatch.setattr(api, "now", lambda: NOW)
    return client


def add_room(client, name="Atlas"):
    return client.post("/api/rooms", json={"name": name, "capacity": 8}).json()["id"]


def book(client, room_id, start, end, user="Sam"):
    response = client.post(
        "/api/bookings",
        json={"room_id": room_id, "start": start, "end": end},
        headers={"X-User": user},
    )
    assert response.status_code == 201
    return response.json()


def store_started_booking(room_id, user="Sam"):
    """A booking that started before NOW (the API refuses to make one, so store it directly)."""
    return db.create_booking(room_id, user, datetime(2026, 12, 21, 14), datetime(2026, 12, 21, 15))


def mine(client, user="Sam"):
    return client.get("/api/bookings/mine", headers={"X-User": user})


def cancel(client, booking_id, user="Sam"):
    headers = {} if user is None else {"X-User": user}
    return client.delete(f"/api/bookings/{booking_id}", headers=headers)


# 12. no X-User or a blank one -> 400 (AC3.1.3)
@pytest.mark.parametrize("headers", [{}, {"X-User": "   "}])
def test_list_without_a_name_answers_400(my_client, headers):
    response = my_client.get("/api/bookings/mine", headers=headers)

    assert response.status_code == 400
    assert response.json() == {"detail": NAME_REQUIRED}


# 13. only Sam's not-yet-ended bookings, earliest first (AC3.1.1); none -> [] (AC3.1.2)
def test_list_shows_only_the_callers_bookings_earliest_first(my_client):
    atlas = add_room(my_client)
    later = book(my_client, atlas, "2026-12-22T14:00:00", "2026-12-22T15:00:00")
    earlier = book(my_client, atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00")
    book(my_client, atlas, "2026-12-22T12:00:00", "2026-12-22T13:00:00", user="Alex")
    in_progress = store_started_booking(atlas)

    response = mine(my_client, user="  Sam ")

    assert response.status_code == 200
    assert response.json() == [in_progress, earlier, later]


def test_list_with_no_bookings_is_empty(my_client):
    response = mine(my_client)

    assert response.status_code == 200
    assert response.json() == []


# 14. own upcoming booking -> 204 with no body, then gone from the list (AC3.2.1)
def test_cancel_own_upcoming_booking_answers_204_and_it_is_gone(my_client):
    atlas = add_room(my_client)
    booking = book(my_client, atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00")

    response = cancel(my_client, booking["id"])

    assert response.status_code == 204
    assert response.content == b""
    assert mine(my_client).json() == []


# 15. Alex's booking -> 403, the booking stays, the body holds no name (AC3.2.2, S3.5)
def test_cancel_someone_elses_booking_answers_403(my_client):
    atlas = add_room(my_client)
    alexs = book(my_client, atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00", user="Alex")

    response = cancel(my_client, alexs["id"])

    assert response.status_code == 403
    assert response.json() == {"detail": NOT_YOURS}
    assert "Alex" not in response.text
    assert mine(my_client, user="Alex").json() == [alexs]


# 16. unknown id -> 404 (AC3.2.3); a bad or out-of-range id -> 404 JSON, never 422 (NFR2.5)
@pytest.mark.parametrize("booking_id", ["999", "abc", "0", "99999999999", "+5", "2147483648"])
def test_cancel_unknown_or_bad_id_answers_404(my_client, booking_id):
    response = cancel(my_client, booking_id)

    assert response.status_code == 404
    assert response.json() == {"detail": BOOKING_NOT_FOUND}


# 17. own in-progress booking -> 409, and it stays (BR7.5)
def test_cancel_started_booking_answers_409(my_client):
    atlas = add_room(my_client)
    in_progress = store_started_booking(atlas)

    response = cancel(my_client, in_progress["id"])

    assert response.status_code == 409
    assert response.json() == {"detail": ALREADY_STARTED}
    assert mine(my_client).json() == [in_progress]


# 18. DELETE without X-User -> 400, before the id is looked at (BR7.1)
@pytest.mark.parametrize("booking_id", ["1", "abc"])
def test_cancel_without_a_name_answers_400(my_client, booking_id):
    atlas = add_room(my_client)
    book(my_client, atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00")

    response = cancel(my_client, booking_id, user=None)

    assert response.status_code == 400
    assert response.json() == {"detail": NAME_REQUIRED}
    assert len(mine(my_client).json()) == 1


# 19. the request log lines for U3 calls hold method, path, status and ms, never the name (O3.2)
def test_request_log_for_u3_calls_has_no_name(my_client, caplog):
    atlas = add_room(my_client)
    booking = book(my_client, atlas, "2026-12-22T10:00:00", "2026-12-22T11:00:00", "Zebediah")
    caplog.set_level(logging.INFO, logger="roombooker")

    mine(my_client, user="Zebediah")
    cancel(my_client, booking["id"], user="Zebediah")

    messages = [record.getMessage() for record in caplog.records]
    assert any(re.fullmatch(r"GET /api/bookings/mine 200 \d+ms", m) for m in messages)
    assert any(
        re.fullmatch(rf"DELETE /api/bookings/{booking['id']} 204 \d+ms", m) for m in messages
    )
    assert "Zebediah" not in caplog.text
