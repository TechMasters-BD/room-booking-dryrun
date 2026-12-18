"""Health poller (Observability Setup, Q2 = A): a person starts it on the laptop beside the deploy.

Usage, from the workspace root (the backend's venv has httpx):

    backend/.venv/bin/python backend/scripts/watch_health.py [--base-url http://localhost:8080]
        [--log monitoring/health.log] [--interval 60]
    backend/.venv/bin/python backend/scripts/watch_health.py --report [--days 30]

Every interval it asks `/api/health` through nginx and appends one line to the log:
`2026-12-21T09:30:00 OK` or `2026-12-21T09:31:00 FAIL 503 API not reachable.` After 3 failures
in a row it prints a loud warning (with a terminal bell), and it says so when health is back.
`--report` prints the availability SLO from the log: the share of OK checks during office hours
(Mon-Fri 08:00-18:00, laptop time) over the last N days. The target is 99%.
Stop it with Ctrl+C. httpx only.
"""

import argparse
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import httpx

DEFAULT_BASE_URL = "http://localhost:8080"
DEFAULT_LOG = Path("monitoring/health.log")
DEFAULT_INTERVAL_SECONDS = 60
FAILURES_BEFORE_WARNING = 3
TIMEOUT_SECONDS = 10
OFFICE_OPENS = 8
OFFICE_CLOSES = 18
SLO_TARGET_PERCENT = 99.0
TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"


def check(client):
    """Ask /api/health once. Returns (ok, detail)."""
    try:
        response = client.get("/api/health")
    except httpx.TransportError as error:
        return False, f"not reachable ({type(error).__name__})"
    try:
        body = response.json()
    except ValueError:
        body = None
    if response.status_code == 200 and body == {"status": "ok"}:
        return True, "ok"
    if isinstance(body, dict) and "detail" in body:
        return False, f"{response.status_code} {body['detail']}"
    return False, f"{response.status_code} unexpected body"


def log_line(at, ok, detail):
    stamp = at.strftime(TIME_FORMAT)
    return f"{stamp} OK" if ok else f"{stamp} FAIL {detail}"


class Alarm:
    """Counts failures in a row; speaks once when it reaches the threshold and once on recovery."""

    def __init__(self, threshold=FAILURES_BEFORE_WARNING):
        self.threshold = threshold
        self.failures = 0
        self.warned = False

    def record(self, ok):
        if ok:
            self.failures = 0
            if self.warned:
                self.warned = False
                return "Room Booker health is OK again."
            return None
        self.failures += 1
        if self.failures == self.threshold:
            self.warned = True
            return f"WARNING: Room Booker health check failed {self.threshold} times in a row."
        return None


def _office_hours(at):
    return at.weekday() < 5 and OFFICE_OPENS <= at.hour < OFFICE_CLOSES


def slo_report(lines, now, days):
    """Share of OK checks in office hours over the last `days` days; skips unreadable lines."""
    since = now - timedelta(days=days)
    checks = ok = 0
    for line in lines:
        parts = line.split(" ", 2)
        if len(parts) < 2 or parts[1] not in ("OK", "FAIL"):
            continue
        try:
            at = datetime.strptime(parts[0], TIME_FORMAT)
        except ValueError:
            continue
        if at < since or at > now or not _office_hours(at):
            continue
        checks += 1
        ok += parts[1] == "OK"
    percent = round(100.0 * ok / checks, 2) if checks else None
    return {"checks": checks, "ok": ok, "percent": percent}


def poll_once(client, log_path, alarm, now):
    """One check, appended to the log. Returns the alarm's message, if any."""
    ok, detail = check(client)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log:
        log.write(log_line(now, ok, detail) + "\n")
    return alarm.record(ok)


def _report(log_path, days):
    if not log_path.exists():
        print(f"No log at {log_path}: start the poller first.")
        return 1
    lines = log_path.read_text(encoding="utf-8").splitlines()
    report = slo_report(lines, now=datetime.now(), days=days)
    if report["percent"] is None:
        print(f"No office-hour checks in the last {days} days.")
        return 1
    met = "met" if report["percent"] >= SLO_TARGET_PERCENT else "NOT met"
    print(
        f"Availability, office hours, last {days} days: {report['percent']}% "
        f"({report['ok']} of {report['checks']} checks OK); target {SLO_TARGET_PERCENT}%: {met}"
    )
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_SECONDS)
    parser.add_argument("--report", action="store_true", help="print the SLO from the log and stop")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args(argv)

    if args.report:
        return _report(args.log, args.days)

    alarm = Alarm()
    print(f"Watching {args.base_url}/api/health every {args.interval:g} s; log: {args.log}")
    with httpx.Client(base_url=args.base_url, timeout=TIMEOUT_SECONDS) as client:
        try:
            while True:
                said = poll_once(client, args.log, alarm, now=datetime.now())
                if said:
                    print(("\a" if said.startswith("WARNING") else "") + said, flush=True)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("Stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
