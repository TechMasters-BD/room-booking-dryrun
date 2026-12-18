"""Deploy smoke check (U5, D12, NFR2.4, NFR3.4): scripts/smoke_check.py against a fake API.

Every test gives the script an httpx.Client on an httpx.MockTransport with canned answers and a
fixed laptop clock. No server, no network, no Docker.
"""

import importlib.util
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import pytest

BASE_URL = "http://localhost:8080"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "smoke_check.py"
APP_PAGE = '<!doctype html><html><body><div id="root"></div></body></html>'
IN_THE_PAST = "A booking cannot start in the past."
LAPTOP_NOW = datetime(2026, 12, 21, 14, 5)


@pytest.fixture
def smoke():
    """Load scripts/smoke_check.py as a module (scripts/ is not a package)."""
    spec = importlib.util.spec_from_file_location("smoke_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeApi:
    """Answers like nginx plus the API; `answers` replaces the answer for one (method, path).

    Bookings follow the API's past-start rule against `api_now`, the API container's clock.
    """

    def __init__(self, api_now=LAPTOP_NOW, answers=None):
        self.api_now = api_now
        self.answers = answers or {}
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        key = (request.method, request.url.path)
        if key in self.answers:
            return self.answers[key]
        if key == ("GET", "/api/health"):
            return httpx.Response(200, json={"status": "ok"})
        if key == ("GET", "/api/rooms"):
            return httpx.Response(200, json=[])
        if key == ("POST", "/api/rooms"):
            body = json.loads(request.content)
            return httpx.Response(201, json={"id": 7, **body})
        if key == ("POST", "/api/bookings"):
            return self.book(request)
        if key == ("GET", "/"):
            return httpx.Response(200, text=APP_PAGE, headers={"Content-Type": "text/html"})
        return httpx.Response(404, json={"detail": "Not Found"})

    def book(self, request):
        body = json.loads(request.content)
        start = datetime.fromisoformat(body["start"])
        if start < self.api_now:
            return httpx.Response(422, json={"detail": IN_THE_PAST})
        return httpx.Response(201, json={"id": 1, "user": request.headers["X-User"], **body})

    def bookings(self):
        return [r for r in self.requests if (r.method, r.url.path) == ("POST", "/api/bookings")]


def client_for(handler):
    return httpx.Client(transport=httpx.MockTransport(handler), base_url=BASE_URL)


def results_by_name(results):
    return {name: (ok, detail) for name, ok, detail in results}


def run(smoke, api, now=LAPTOP_NOW):
    with client_for(api) as client:
        return results_by_name(smoke.run(BASE_URL, client, now))


def booking_starts(api):
    return [json.loads(r.content)["start"] for r in api.bookings()]


def test_all_good_passes_every_check_and_exits_0(smoke, capsys):
    with client_for(FakeApi()) as client:
        code = smoke.main(["--base-url", BASE_URL], client=client, now=LAPTOP_NOW)

    lines = capsys.readouterr().out.splitlines()
    check_lines = [line for line in lines if line.startswith(("PASS", "FAIL"))]
    assert code == 0
    assert len(check_lines) >= 6
    assert all(line.startswith("PASS") for line in check_lines)


def test_health_not_ok_fails_health_and_exits_1(smoke, capsys):
    api = FakeApi(answers={("GET", "/api/health"): httpx.Response(200, json={"status": "down"})})

    with client_for(api) as client:
        code = smoke.main(["--base-url", BASE_URL], client=client, now=LAPTOP_NOW)

    results = run(smoke, api)
    assert code == 1
    assert results["health"][0] is False
    assert "FAIL health" in capsys.readouterr().out


def test_rooms_answering_html_fails_rooms_check(smoke):
    html = httpx.Response(200, text=APP_PAGE, headers={"Content-Type": "text/html"})
    api = FakeApi(answers={("GET", "/api/rooms"): html})

    results = run(smoke, api)

    assert results["rooms"][0] is False
    assert results["health"][0] is True


def test_unknown_api_path_without_detail_fails_json_errors_check(smoke):
    api = FakeApi()
    plain = httpx.Response(404, text="404 Not Found", headers={"Content-Type": "text/plain"})
    api.answers[("GET", smoke.UNKNOWN_PATH)] = plain

    results = run(smoke, api)

    assert smoke.UNKNOWN_PATH.startswith("/api/")
    assert results["json errors"][0] is False


def test_page_without_root_element_fails_page_check(smoke):
    other = httpx.Response(200, text="<html><body>Welcome to nginx!</body></html>")
    api = FakeApi(answers={("GET", "/"): other})

    results = run(smoke, api)

    assert results["page"][0] is False


def test_past_start_booking_is_sent_as_smoke_check_and_refused(smoke):
    api = FakeApi()

    results = run(smoke, api)

    past = json.loads(api.bookings()[0].content)
    start = datetime.fromisoformat(past["start"])
    assert api.bookings()[0].headers["X-User"] == "smoke-check"
    assert start == datetime(2026, 12, 21, 13, 45)
    assert datetime.fromisoformat(past["end"]) - start == timedelta(minutes=15)
    assert past["room_id"] == 7
    assert results["past start refused"] == (True, results["past start refused"][1])


def test_past_start_booked_means_api_clock_is_behind(smoke):
    api = FakeApi(api_now=LAPTOP_NOW - timedelta(hours=1))

    results = run(smoke, api)

    ok, detail = results["past start refused"]
    assert ok is False
    assert "API clock is behind" in detail


def test_future_booking_is_the_next_quarter_hour_and_booked(smoke):
    api = FakeApi()

    results = run(smoke, api)

    future = json.loads(api.bookings()[1].content)
    assert api.bookings()[1].headers["X-User"] == "smoke-check"
    assert future["start"] == "2026-12-21T14:15:00"
    assert future["end"] == "2026-12-21T14:30:00"
    assert results["future start booked"][0] is True


def test_future_booking_skips_a_quarter_hour_under_2_minutes_away(smoke):
    api = FakeApi(api_now=datetime(2026, 12, 21, 14, 14))

    run(smoke, api, now=datetime(2026, 12, 21, 14, 14))

    assert booking_starts(api) == ["2026-12-21T13:45:00", "2026-12-21T14:30:00"]


def test_future_booking_refused_as_past_means_api_clock_is_ahead(smoke):
    api = FakeApi(api_now=LAPTOP_NOW + timedelta(hours=1))

    results = run(smoke, api)

    ok, detail = results["future start booked"]
    assert ok is False
    assert "API clock is ahead" in detail


def test_connection_refused_fails_every_check_without_traceback(smoke, capsys):
    def refuse(request):
        raise httpx.ConnectError("Connection refused", request=request)

    with client_for(refuse) as client:
        code = smoke.main(["--base-url", BASE_URL], client=client, now=LAPTOP_NOW)

    out = capsys.readouterr()
    check_lines = [line for line in out.out.splitlines() if line.startswith(("PASS", "FAIL"))]
    assert code == 1
    assert len(check_lines) >= 6
    assert all(line.startswith("FAIL") and "API not reachable" in line for line in check_lines)
    assert "Traceback" not in out.out + out.err


def test_room_name_has_time_and_random_letters_and_is_printed(smoke, capsys):
    api = FakeApi()

    with client_for(api) as client:
        smoke.main(["--base-url", BASE_URL], client=client, now=LAPTOP_NOW)

    created = [r for r in api.requests if (r.method, r.url.path) == ("POST", "/api/rooms")]
    name = json.loads(created[0].content)["name"]
    assert re.fullmatch(r"smoke-20261221-140500-[a-z]{4}", name)
    assert name in capsys.readouterr().out
