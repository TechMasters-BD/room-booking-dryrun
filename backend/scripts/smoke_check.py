"""Deploy smoke check (U5 D12, NFR2.4, NFR3.4): run by a person after `docker compose up`.

Usage, from the workspace root (uses the backend's own venv, where httpx is installed by
`make setup`):

    backend/.venv/bin/python backend/scripts/smoke_check.py [--base-url http://localhost:8080]

Through nginx it checks: `/api/health` is {"status": "ok"}; `/api/rooms` is a JSON list; an
unknown `/api/...` path answers JSON with `detail`; `/` serves the app page. Then it creates one
room named `smoke-YYYYMMDD-HHMMSS-<4 letters>` and posts two bookings as `X-User: smoke-check`
to compare the API container's clock with this laptop's:

- a booking starting 15 minutes before the current quarter hour must be refused (422, past
  start); if it is booked, the API clock is behind the laptop's;
- a booking at the next quarter hour (or the one after, if the next is under 2 minutes away)
  must be booked (201); if it is refused as past, the API clock is ahead.

Rooms cannot be deleted in this app: each run leaves its room and one booking behind (accepted,
see docs/deploy.md). It prints one PASS or FAIL line per check and exits 0 or 1. httpx only.
"""

import argparse
import random
import string
import sys
from datetime import datetime, timedelta

import httpx

DEFAULT_BASE_URL = "http://localhost:8080"
UNKNOWN_PATH = "/api/smoke-check-no-such-path"
APP_ROOT_ELEMENT = '<div id="root">'
SMOKE_USER = "smoke-check"
IN_THE_PAST = "A booking cannot start in the past."
NOT_REACHABLE = "API not reachable"
QUARTER = timedelta(minutes=15)
TOO_CLOSE = timedelta(minutes=2)
TIMEOUT_SECONDS = 10


class CheckFailed(Exception):
    """One check did not hold; the message says why."""


def _get(client, url):
    try:
        return client.get(url)
    except httpx.TransportError as error:
        raise CheckFailed(f"{NOT_REACHABLE} ({type(error).__name__})") from None


def _post(client, url, body, headers=None):
    try:
        return client.post(url, json=body, headers=headers)
    except httpx.TransportError as error:
        raise CheckFailed(f"{NOT_REACHABLE} ({type(error).__name__})") from None


def _json(response):
    if "application/json" not in response.headers.get("Content-Type", ""):
        content_type = response.headers.get("Content-Type", "none")
        raise CheckFailed(f"{response.status_code}, not JSON (Content-Type: {content_type})")
    try:
        return response.json()
    except ValueError:
        raise CheckFailed(f"{response.status_code}, body is not valid JSON") from None


def _detail(response):
    try:
        return response.json().get("detail")
    except (ValueError, AttributeError):
        return response.text[:80]


def check_health(client, base_url):
    response = _get(client, f"{base_url}/api/health")
    body = _json(response)
    if response.status_code != 200 or body != {"status": "ok"}:
        raise CheckFailed(f"{response.status_code} {body}")
    return '{"status": "ok"}'


def check_rooms(client, base_url):
    response = _get(client, f"{base_url}/api/rooms")
    body = _json(response)
    if response.status_code != 200 or not isinstance(body, list):
        raise CheckFailed(f"{response.status_code}, expected a JSON list")
    return f"{len(body)} rooms listed"


def check_json_errors(client, base_url):
    response = _get(client, f"{base_url}{UNKNOWN_PATH}")
    body = _json(response)
    if not isinstance(body, dict) or not isinstance(body.get("detail"), str):
        raise CheckFailed(f"{response.status_code}, no JSON detail")
    return f'{response.status_code} {{"detail": "{body["detail"]}"}}'


def check_page(client, base_url):
    response = _get(client, f"{base_url}/")
    if response.status_code != 200 or APP_ROOT_ELEMENT not in response.text:
        raise CheckFailed(f"{response.status_code}, not the app page")
    return "app page served"


def room_name(now):
    letters = "".join(random.choices(string.ascii_lowercase, k=4))
    return f"smoke-{now:%Y%m%d-%H%M%S}-{letters}"


def create_room(client, base_url, name):
    response = _post(client, f"{base_url}/api/rooms", {"name": name, "capacity": 1})
    if response.status_code != 201:
        raise CheckFailed(f"{response.status_code} {_detail(response)}")
    return response.json()["id"]


def quarter_floor(now):
    return now.replace(minute=now.minute - now.minute % 15, second=0, microsecond=0)


def past_start(now):
    """15 minutes before the current quarter hour: in the past by 15 to 30 minutes."""
    return quarter_floor(now) - QUARTER


def future_start(now):
    """The next quarter hour, or the one after when the next is under 2 minutes away."""
    start = quarter_floor(now) + QUARTER
    if start - now < TOO_CLOSE:
        start += QUARTER
    return start


def _book(client, base_url, room_id, start):
    body = {
        "room_id": room_id,
        "start": start.isoformat(timespec="seconds"),
        "end": (start + QUARTER).isoformat(timespec="seconds"),
    }
    return _post(client, f"{base_url}/api/bookings", body, headers={"X-User": SMOKE_USER})


def check_past_start_refused(client, base_url, room_id, now):
    start = past_start(now)
    response = _book(client, base_url, room_id, start)
    detail = _detail(response)
    if response.status_code == 422 and detail == IN_THE_PAST:
        return f"{start:%H:%M} refused as past"
    if response.status_code == 201:
        raise CheckFailed(f"{start:%H:%M} was booked: API clock is behind the laptop's")
    raise CheckFailed(f"{start:%H:%M}: {response.status_code} {detail}")


def check_future_start_booked(client, base_url, room_id, now):
    start = future_start(now)
    response = _book(client, base_url, room_id, start)
    detail = _detail(response)
    if response.status_code == 201:
        return f"{start:%H:%M} booked"
    if response.status_code == 422 and detail == IN_THE_PAST:
        raise CheckFailed(f"{start:%H:%M} refused as past: API clock is ahead of the laptop's")
    raise CheckFailed(f"{start:%H:%M}: {response.status_code} {detail}")


def _attempt(results, name, check, *args):
    try:
        results.append((name, True, check(*args)))
    except CheckFailed as failure:
        results.append((name, False, str(failure)))


def run(base_url, client, now=None, name=None):
    """Run every check; a list of (name, ok, detail). `now` is the laptop's clock."""
    now = now or datetime.now()
    name = name or room_name(now)
    base_url = base_url.rstrip("/")
    results = []
    _attempt(results, "health", check_health, client, base_url)
    _attempt(results, "rooms", check_rooms, client, base_url)
    _attempt(results, "json errors", check_json_errors, client, base_url)
    _attempt(results, "page", check_page, client, base_url)
    try:
        room_id = create_room(client, base_url, name)
        results.append(("test room", True, f"created {name}"))
    except CheckFailed as failure:
        results.append(("test room", False, f"{name} not created: {failure}"))
        for check_name in ("past start refused", "future start booked"):
            results.append((check_name, False, f"no test room: {failure}"))
        return results
    booking_args = (client, base_url, room_id, now)
    _attempt(results, "past start refused", check_past_start_refused, *booking_args)
    _attempt(results, "future start booked", check_future_start_booked, *booking_args)
    return results


def main(argv=None, client=None, now=None):
    parser = argparse.ArgumentParser(description="Smoke-check the Room Booker deploy.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args(argv)
    now = now or datetime.now()
    name = room_name(now)
    print(f"Smoke check of {args.base_url} at laptop time {now:%Y-%m-%d %H:%M:%S}")
    print(f"Test room: {name}")
    if client is None:
        with httpx.Client(timeout=TIMEOUT_SECONDS) as own_client:
            results = run(args.base_url, own_client, now, name)
    else:
        results = run(args.base_url, client, now, name)
    for check_name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {check_name}: {detail}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
