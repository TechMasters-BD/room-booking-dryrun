"""GET /api/rooms/{room_id}/day and GET /api/rooms/available through the httpx test client,
with the API clock fixed at Monday 2026-12-21 09:05."""

import logging
import re
from datetime import datetime

import pytest

from roombooker import api, db

NOW = datetime(2026, 12, 21, 9, 5)

ROOM_NOT_FOUND = "Room not found."
DATE_MESSAGE = "Date must be like 2026-12-21."
PEOPLE_MESSAGE = "People must be a whole number of at least 1."
BAD_DATE_TIME = "Start and end must be date-times like 2026-12-21T10:15:00."
QUARTER_HOUR = "Times must be on the quarter hour (:00, :15, :30 or :45)."
END_AFTER_START = "The end must be after the start."
TOO_LONG = "A booking can last at most 2 hours."
IN_THE_PAST = "A booking cannot start in the past."


@pytest.fixture
def day_client(client, monkeypatch):
    monkeypatch.setattr(api, "now", lambda: NOW)
    return client


def add_room(client, name, capacity):
    return client.post("/api/rooms", json={"name": name, "capacity": capacity}).json()


def book(client, room_id, start, end, user="Sam"):
    response = client.post(
        "/api/bookings",
        json={"room_id": room_id, "start": start, "end": end},
        headers={"X-User": user},
    )
    assert response.status_code == 201
    return response.json()


def find(client, people="8", start="2026-12-21T10:00:00", end="2026-12-21T11:00:00"):
    params = {"people": people, "start": start, "end": end}
    return client.get(
        "/api/rooms/available", params={k: v for k, v in params.items() if v is not None}
    )


def stored_rows():
    with db.connect() as conn:
        rooms = conn.execute("SELECT * FROM rooms ORDER BY id").fetchall()
        bookings = conn.execute("SELECT * FROM bookings ORDER BY id").fetchall()
    return rooms, bookings


# 12. a room's day as slots, with no X-User (AC4.1.1, S4.6)
def test_day_view_answers_the_slots_without_a_name(day_client):
    atlas = add_room(day_client, "Atlas", 10)
    book(day_client, atlas["id"], "2026-12-21T10:00:00", "2026-12-21T11:00:00")

    response = day_client.get(f"/api/rooms/{atlas['id']}/day", params={"date": "2026-12-21"})

    assert response.status_code == 200
    assert response.json() == [
        {"start": "2026-12-21T00:00:00", "end": "2026-12-21T10:00:00", "status": "free"},
        {"start": "2026-12-21T10:00:00", "end": "2026-12-21T11:00:00", "status": "booked"},
        {"start": "2026-12-21T11:00:00", "end": "2026-12-22T00:00:00", "status": "free"},
    ]
    assert "Sam" not in response.text


def test_day_view_of_a_day_with_no_booking_is_one_free_slot(day_client):
    atlas = add_room(day_client, "Atlas", 10)

    response = day_client.get(f"/api/rooms/{atlas['id']}/day?date=2026-12-25")

    assert response.json() == [
        {"start": "2026-12-25T00:00:00", "end": "2026-12-26T00:00:00", "status": "free"},
    ]


# 13. unknown room -> 404 (AC4.1.4); a bad id -> 404 JSON, never 422, before the date check
def test_day_view_of_an_unknown_room_answers_404(day_client):
    response = day_client.get("/api/rooms/999/day?date=2026-12-21")

    assert response.status_code == 404
    assert response.json() == {"detail": ROOM_NOT_FOUND}


@pytest.mark.parametrize("room_id", ["abc", "0", "99999999999", "2147483648", "+5", "1.0"])
def test_day_view_with_a_bad_room_id_answers_404(day_client, room_id):
    response = day_client.get(f"/api/rooms/{room_id}/day")

    assert response.status_code == 404
    assert response.json() == {"detail": ROOM_NOT_FOUND}


# 14. missing or bad date -> 422; SQL in the date is only a refused value (S4.1)
@pytest.mark.parametrize("query", ["", "?date=", "?date=2026-02-30", "?date=21-12-2026"])
def test_day_view_with_a_missing_or_bad_date_answers_422(day_client, query):
    atlas = add_room(day_client, "Atlas", 10)

    response = day_client.get(f"/api/rooms/{atlas['id']}/day{query}")

    assert response.status_code == 422
    assert response.json() == {"detail": DATE_MESSAGE}


def test_a_bad_date_is_refused_before_the_room_is_looked_up(day_client):
    response = day_client.get("/api/rooms/999/day?date=nope")

    assert response.status_code == 422
    assert response.json() == {"detail": DATE_MESSAGE}


def test_sql_in_the_query_is_refused_and_changes_nothing(day_client):
    atlas = add_room(day_client, "Atlas", 10)
    book(day_client, atlas["id"], "2026-12-21T10:00:00", "2026-12-21T11:00:00")
    before = stored_rows()

    day = day_client.get(f"/api/rooms/{atlas['id']}/day", params={"date": "2026-12-21' OR '1'='1"})
    search = find(day_client, start="2026-12-21T10:00:00'; DELETE FROM bookings; --")

    assert day.status_code == 422
    assert day.json() == {"detail": DATE_MESSAGE}
    assert search.status_code == 422
    assert search.json() == {"detail": BAD_DATE_TIME}
    assert stored_rows() == before


# 15. rooms with enough seats and no overlapping booking, by name (AC4.2.1); none -> []
def test_finder_lists_the_rooms_that_fit_and_are_free(day_client):
    atlas = add_room(day_client, "Atlas", 10)
    add_room(day_client, "Cove", 6)
    boreal = add_room(day_client, "Boreal", 12)
    book(day_client, boreal["id"], "2026-12-21T10:00:00", "2026-12-21T11:00:00")

    response = find(day_client)

    assert response.status_code == 200
    assert response.json() == [atlas]


def test_finder_answers_an_empty_list_when_no_room_fits(day_client):
    add_room(day_client, "Cove", 6)

    response = find(day_client)

    assert response.status_code == 200
    assert response.json() == []


# 16. people 0, not a number, or missing -> 422 (AC4.2.3); checked before the times
@pytest.mark.parametrize("people", ["0", "abc", None, "", "-1", "2147483648"])
def test_finder_refuses_a_bad_number_of_people(day_client, people):
    response = find(day_client, people=people, start="2026-12-21T10:10:00")

    assert response.status_code == 422
    assert response.json() == {"detail": PEOPLE_MESSAGE}


# 17. the booking time rules with U2's messages, in U2's order (AC4.2.3, BR10.2)
@pytest.mark.parametrize(
    ("start", "end", "message"),
    [
        ("2026-12-21T10:10:00", "2026-12-21T11:00:00", QUARTER_HOUR),
        ("2026-12-21T10:00:00", "2026-12-21T12:15:00", TOO_LONG),
        ("2026-12-21T11:00:00", "2026-12-21T10:00:00", END_AFTER_START),
        ("2026-12-21T09:00:00", "2026-12-21T10:00:00", IN_THE_PAST),
        (None, "2026-12-21T11:00:00", BAD_DATE_TIME),
        ("2026-12-21T10:00:00", None, BAD_DATE_TIME),
        # several rules broken at once: the first in U2's order answers
        ("2026-12-21T08:10:00", "2026-12-21T08:00:00", QUARTER_HOUR),
        ("2026-12-21T08:00:00", "2026-12-21T07:00:00", END_AFTER_START),
        ("2026-12-21T06:00:00", "2026-12-21T09:00:00", TOO_LONG),
    ],
)
def test_finder_applies_the_booking_time_rules(day_client, start, end, message):
    add_room(day_client, "Atlas", 10)

    response = find(day_client, start=start, end=end)

    assert response.status_code == 422
    assert response.json() == {"detail": message}


# 18. the request log line for a U4 call has method, path, status and ms, never the name (O4.2)
def test_request_log_for_u4_calls_has_no_name(day_client, caplog):
    atlas = add_room(day_client, "Atlas", 10)
    caplog.set_level(logging.INFO, logger="roombooker")

    day_client.get(f"/api/rooms/{atlas['id']}/day?date=2026-12-21", headers={"X-User": "Sam"})
    day_client.get(
        "/api/rooms/available?people=2&start=2026-12-21T10:00:00&end=2026-12-21T11:00:00",
        headers={"X-User": "Sam"},
    )

    messages = [record.getMessage() for record in caplog.records]
    assert any(re.fullmatch(rf"GET /api/rooms/{atlas['id']}/day 200 \d+ms", m) for m in messages)
    assert any(re.fullmatch(r"GET /api/rooms/available 200 \d+ms", m) for m in messages)
    assert "Sam" not in caplog.text
