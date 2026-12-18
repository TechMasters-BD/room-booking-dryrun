"""API behaviour through the httpx test client: health, rooms, error bodies and the request log."""

import logging
import re

from roombooker import db

NOT_AN_OBJECT = "Request body must be a JSON object."
SOMETHING_WENT_WRONG = "Something went wrong."


# 15. GET /api/health -> 200 {"status": "ok"} (BR2.1, AC5.1.1)
def test_health_answers_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_does_not_touch_the_database(client, monkeypatch):
    def broken_connect():
        raise RuntimeError("database down")

    monkeypatch.setattr(db, "connect", broken_connect)

    assert client.get("/api/health").json() == {"status": "ok"}


# 16. POST /api/rooms "Atlas"/8 -> 201 with id, name, capacity; it is listed (AC1.1.1, BR1.4)
def test_create_room_answers_201_and_the_room_is_listed(client):
    response = client.post("/api/rooms", json={"name": "  Atlas ", "capacity": 8})

    assert response.status_code == 201
    room = response.json()
    assert isinstance(room["id"], int)
    assert room == {"id": room["id"], "name": "Atlas", "capacity": 8}
    assert client.get("/api/rooms").json() == [room]


# 17. empty name -> 422 with detail; capacity 0 / 2.5 -> 422 with detail (AC1.1.2, AC1.1.3)
def test_create_room_with_empty_name_is_422(client):
    response = client.post("/api/rooms", json={"name": "   ", "capacity": 8})

    assert response.status_code == 422
    assert response.json() == {"detail": "Room name is required."}


def test_create_room_with_bad_capacity_is_422(client):
    for capacity in (0, 2.5):
        response = client.post("/api/rooms", json={"name": "Atlas", "capacity": capacity})

        assert response.status_code == 422
        assert response.json() == {"detail": "Capacity must be a whole number from 1 to 1000."}
    assert client.get("/api/rooms").json() == []


# 18. "atlas" after "Atlas" -> 409 "A room with that name already exists." (AC1.1.4)
def test_create_room_with_name_taken_ignoring_case_is_409(client):
    client.post("/api/rooms", json={"name": "Atlas", "capacity": 8})

    response = client.post("/api/rooms", json={"name": "atlas", "capacity": 4})

    assert response.status_code == 409
    assert response.json() == {"detail": "A room with that name already exists."}
    assert [room["name"] for room in client.get("/api/rooms").json()] == ["Atlas"]


# 19. GET /api/rooms empty -> []; "Boreal", "atlas" -> sorted by name (AC1.2.1, AC1.2.2)
def test_list_rooms_is_empty_then_sorted_by_name(client):
    assert client.get("/api/rooms").json() == []

    client.post("/api/rooms", json={"name": "Boreal", "capacity": 12})
    client.post("/api/rooms", json={"name": "atlas", "capacity": 8})

    response = client.get("/api/rooms")
    assert response.status_code == 200
    assert [(room["name"], room["capacity"]) for room in response.json()] == [
        ("atlas", 8),
        ("Boreal", 12),
    ]


# 20. body not JSON or not an object -> 422 detail; 404 and 405 have {"detail": ...} (NFR2.1)
def test_create_room_body_must_be_a_json_object(client):
    bodies = ["not json", "[1, 2]", '"Atlas"', "", "null"]
    for body in bodies:
        response = client.post(
            "/api/rooms", content=body, headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 422, body
        assert response.json() == {"detail": NOT_AN_OBJECT}, body


def test_unknown_path_and_wrong_method_answer_with_detail(client):
    not_found = client.get("/api/nothing-here")
    wrong_method = client.delete("/api/rooms")

    assert not_found.status_code == 404
    assert list(not_found.json()) == ["detail"]
    assert isinstance(not_found.json()["detail"], str)
    assert wrong_method.status_code == 405
    assert list(wrong_method.json()) == ["detail"]
    assert isinstance(wrong_method.json()["detail"], str)


# 21. forced database failure -> 500 "Something went wrong."; traceback in the log only;
#     one request log line with method, path, status and ms, and no body (NFR2.2, O1.1-O1.3)
def test_database_failure_is_500_with_the_cause_only_in_the_log(client, monkeypatch, caplog):
    def broken_list_rooms():
        raise RuntimeError("disk I/O error at /secret/path/roombooker.db")

    monkeypatch.setattr(db, "list_rooms", broken_list_rooms)
    caplog.set_level(logging.INFO, logger="roombooker")

    response = client.get("/api/rooms")

    assert response.status_code == 500
    assert response.json() == {"detail": SOMETHING_WENT_WRONG}
    assert "secret" not in response.text
    assert "Traceback" in caplog.text
    assert "disk I/O error at /secret/path/roombooker.db" in caplog.text
    messages = [record.getMessage() for record in caplog.records]
    assert any(re.fullmatch(r"GET /api/rooms 500 \d+ms", message) for message in messages)


def test_request_log_line_has_method_path_status_and_ms_but_no_body(client, caplog):
    caplog.set_level(logging.INFO, logger="roombooker")

    client.post("/api/rooms?note=private", json={"name": "Hidden Name", "capacity": 8})

    messages = [record.getMessage() for record in caplog.records]
    assert any(re.fullmatch(r"POST /api/rooms 201 \d+ms", message) for message in messages)
    assert "Hidden Name" not in caplog.text
    assert "private" not in caplog.text
