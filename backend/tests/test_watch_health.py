"""Health poller (Observability Setup, Q2 = A): scripts/watch_health.py against a fake API.

The checks use an httpx.Client on an httpx.MockTransport, and times are passed in, so there is
no server, no network, no Docker and no waiting.
"""

import importlib.util
from datetime import datetime
from pathlib import Path

import httpx
import pytest

BASE_URL = "http://localhost:8080"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "watch_health.py"


@pytest.fixture
def watch():
    """Load scripts/watch_health.py as a module (scripts/ is not a package)."""
    spec = importlib.util.spec_from_file_location("watch_health", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def client_answering(handler):
    return httpx.Client(transport=httpx.MockTransport(handler), base_url=BASE_URL)


# --- one check ---------------------------------------------------------------------------


def test_check_is_ok_when_health_answers_status_ok(watch):
    client = client_answering(lambda request: httpx.Response(200, json={"status": "ok"}))

    assert watch.check(client) == (True, "ok")


def test_check_asks_for_api_health_through_the_base_url(watch):
    seen = []

    def handler(request):
        seen.append(str(request.url))
        return httpx.Response(200, json={"status": "ok"})

    watch.check(client_answering(handler))

    assert seen == [f"{BASE_URL}/api/health"]


def test_check_fails_on_503_and_keeps_the_detail(watch):
    client = client_answering(
        lambda request: httpx.Response(503, json={"detail": "API not reachable."})
    )

    ok, detail = watch.check(client)

    assert ok is False
    assert detail == "503 API not reachable."


def test_check_fails_when_nothing_answers(watch):
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    ok, detail = watch.check(client_answering(handler))

    assert ok is False
    assert detail == "not reachable (ConnectError)"


def test_check_fails_on_200_with_the_wrong_body(watch):
    client = client_answering(lambda request: httpx.Response(200, text="<html></html>"))

    ok, detail = watch.check(client)

    assert ok is False
    assert detail == "200 unexpected body"


# --- log lines ---------------------------------------------------------------------------


def test_log_line_for_ok_and_fail(watch):
    at = datetime(2026, 12, 21, 9, 30, 0)

    assert watch.log_line(at, True, "ok") == "2026-12-21T09:30:00 OK"
    assert watch.log_line(at, False, "503 API not reachable.") == (
        "2026-12-21T09:30:00 FAIL 503 API not reachable."
    )


# --- warnings ----------------------------------------------------------------------------


def test_warns_once_on_the_third_failure_in_a_row(watch):
    alarm = watch.Alarm(threshold=3)

    said = [alarm.record(False) for _ in range(5)]

    assert said[:2] == [None, None]
    assert said[2] == "WARNING: Room Booker health check failed 3 times in a row."
    assert said[3:] == [None, None]


def test_a_success_resets_the_count_before_it_warns(watch):
    alarm = watch.Alarm(threshold=3)

    said = [alarm.record(ok) for ok in (False, False, True, False, False)]

    assert said == [None, None, None, None, None]


def test_says_when_health_is_back_after_a_warning(watch):
    alarm = watch.Alarm(threshold=3)
    for _ in range(3):
        alarm.record(False)

    assert alarm.record(True) == "Room Booker health is OK again."
    assert alarm.record(True) is None


# --- SLO report --------------------------------------------------------------------------


def test_slo_counts_only_office_hours(watch):
    lines = [
        "2026-12-21T09:00:00 OK",  # Monday, office hours
        "2026-12-21T09:01:00 FAIL 503 API not reachable.",  # Monday, office hours
        "2026-12-21T07:59:00 FAIL not reachable (ConnectError)",  # before 08:00
        "2026-12-21T18:00:00 FAIL not reachable (ConnectError)",  # 18:00 is closed
        "2026-12-19T10:00:00 FAIL not reachable (ConnectError)",  # Saturday
    ]

    report = watch.slo_report(lines, now=datetime(2026, 12, 21, 12, 0), days=30)

    assert report == {"checks": 2, "ok": 1, "percent": 50.0}


def test_slo_leaves_out_lines_older_than_the_window(watch):
    lines = [
        "2026-11-20T09:00:00 FAIL not reachable (ConnectError)",  # 31 days before
        "2026-12-21T09:00:00 OK",
    ]

    report = watch.slo_report(lines, now=datetime(2026, 12, 21, 12, 0), days=30)

    assert report == {"checks": 1, "ok": 1, "percent": 100.0}


def test_slo_with_no_office_hour_checks_has_no_percent(watch):
    report = watch.slo_report(
        ["not a log line", ""], now=datetime(2026, 12, 21, 12, 0), days=30
    )

    assert report == {"checks": 0, "ok": 0, "percent": None}


# --- one poll, written to the log ---------------------------------------------------------


def test_poll_once_appends_one_line_and_returns_any_warning(watch, tmp_path):
    log = tmp_path / "monitoring" / "health.log"
    client = client_answering(lambda request: httpx.Response(200, json={"status": "ok"}))
    alarm = watch.Alarm(threshold=3)

    said = watch.poll_once(client, log, alarm, now=datetime(2026, 12, 21, 9, 30))

    assert said is None
    assert log.read_text() == "2026-12-21T09:30:00 OK\n"
