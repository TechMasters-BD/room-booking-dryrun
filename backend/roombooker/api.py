"""The Room Booker API: every route lives here, under /api.

Errors are always {"detail": "<message>"}. One log line per request goes to standard output
(method, path, status, time in ms); a 500 also logs its traceback. Bodies, query strings,
headers and DATABASE_URL are never logged. No CORS middleware: the browser reaches /api on
the same origin (Vite proxy in development, nginx in the deploy).
"""

import json
import logging
import sys
import time
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from roombooker import availability, bookings, db, rooms

NOT_AN_OBJECT = "Request body must be a JSON object."
NAME_TAKEN = "A room with that name already exists."
ROOM_NOT_FOUND = "Room not found."
ALREADY_BOOKED = "That room is already booked at that time."
NOT_YOURS = "You can only cancel your own bookings."
BOOKING_NOT_FOUND = "Booking not found."
ALREADY_STARTED = "This booking has already started."
SOMETHING_WENT_WRONG = "Something went wrong."
PEOPLE_MESSAGE = "People must be a whole number of at least 1."

logger = logging.getLogger("roombooker")


def _configure_logging():
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)


@asynccontextmanager
async def lifespan(_app):
    _configure_logging()
    try:
        db.migrate()
    except Exception as error:
        # One line naming the problem (never the URL), then stop: fail fast.
        logger.error("Database start failed: %s: %s", type(error).__name__, error)
        raise
    yield


app = FastAPI(title="Room Booker API", lifespan=lifespan)


# --- Errors: always {"detail": "<message>"} -----------------------------------------------


def _detail(status_code, message, headers=None):
    return JSONResponse({"detail": message}, status_code=status_code, headers=headers)


@app.exception_handler(StarletteHTTPException)
async def http_error(_request, error):
    return _detail(error.status_code, str(error.detail), getattr(error, "headers", None))


@app.exception_handler(RequestValidationError)
async def validation_error(_request, error):
    problems = error.errors()
    message = problems[0].get("msg", NOT_AN_OBJECT) if problems else NOT_AN_OBJECT
    return _detail(422, message)


@app.exception_handler(Exception)
async def unexpected_error(request, _error):
    # Backstop; the request-log middleware normally turns errors into this 500 first.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return _detail(500, SOMETHING_WENT_WRONG)


@app.middleware("http")
async def log_request(request, call_next):
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        response = _detail(500, SOMETHING_WENT_WRONG)
    elapsed_ms = round((time.perf_counter() - started) * 1000)
    logger.info(
        "%s %s %d %dms", request.method, request.url.path, response.status_code, elapsed_ms
    )
    return response


# --- Routes -------------------------------------------------------------------------------


@app.get("/api/health")
def health():
    """Shallow check: answers without the database (BR2.1)."""
    return {"status": "ok"}


@app.get("/api/rooms")
def list_rooms():
    return db.list_rooms()


async def _read_json_object(request):
    raw = await request.body()
    try:
        body = json.loads(raw)
    except ValueError:
        raise HTTPException(status_code=422, detail=NOT_AN_OBJECT) from None
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail=NOT_AN_OBJECT)
    return body


@app.post("/api/rooms", status_code=201)
async def create_room(request: Request):
    body = await _read_json_object(request)
    try:
        name, name_key, capacity = rooms.clean_room(body)
    except rooms.RoomInputError as error:
        raise HTTPException(status_code=422, detail=error.message) from None
    try:
        return await run_in_threadpool(db.create_room, name, name_key, capacity)
    except db.DuplicateRoomName:
        raise HTTPException(status_code=409, detail=NAME_TAKEN) from None


def now():
    """The API machine's local clock, no zone (BR4.8). Tests replace this function."""
    return datetime.now()


# --- Availability (U4) --------------------------------------------------------------------
# Every query value and the room id are read as optional text, so FastAPI never answers with
# its own 422; the U4 rules give the messages. Neither route reads X-User (BR9.8, BR10.6).


# Declared before the {room_id} route, as contract C1 asks.
@app.get("/api/rooms/available")
async def find_rooms(people: str | None = None, start: str | None = None, end: str | None = None):
    """Checks in the rules.md order: people (422), then the booking time rules in U2's order
    with the server clock (422); then the rooms that fit and are free (BR10.1-BR10.5)."""
    group_size = availability.whole_number(people)
    if group_size is None:
        raise HTTPException(status_code=422, detail=PEOPLE_MESSAGE)
    try:
        start_at = bookings.parse_date_time(start)
        end_at = bookings.parse_date_time(end)
        bookings.check_times(start_at, end_at, now())
    except bookings.BookingInputError as error:
        raise HTTPException(status_code=422, detail=error.message) from None
    return await run_in_threadpool(db.free_rooms, group_size, start_at, end_at)


@app.get("/api/rooms/{room_id}/day")
async def room_day(room_id: str, date: str | None = None):
    """Checks in the rules.md order: room id text (404), date (422), room exists (404); then
    the day as free and booked slots (BR9.1-BR9.7)."""
    number = availability.whole_number(room_id)
    if number is None:
        raise HTTPException(status_code=404, detail=ROOM_NOT_FOUND)
    try:
        day_start, day_end = availability.day_window(date)
    except availability.InputError as error:
        raise HTTPException(status_code=422, detail=error.message) from None
    found = await run_in_threadpool(db.day_bookings, number, day_start, day_end)
    if found is None:
        raise HTTPException(status_code=404, detail=ROOM_NOT_FOUND)
    return availability.day_slots(found, day_start, day_end)


def _caller(x_user):
    """The trimmed X-User name, or 400 (BR4.1, BR4.2, BR6.1, BR7.1)."""
    try:
        return bookings.caller_name(x_user)
    except bookings.CallerNameError as error:
        raise HTTPException(status_code=400, detail=error.message) from None


@app.post("/api/bookings", status_code=201)
async def create_booking(request: Request, x_user: str | None = Header(default=None)):
    """Checks in the rules.md order: name (400), body (422), room (404), times (422), then the
    database guard refuses an overlap (409)."""
    user_name = _caller(x_user)
    body = await _read_json_object(request)
    try:
        room_id, start, end = bookings.clean_booking(body, now())
    except bookings.RoomOutOfRange:
        # No room can have an id outside the database's integer range (BR7.8, NFR1.12).
        raise HTTPException(status_code=404, detail=ROOM_NOT_FOUND) from None
    except bookings.BookingTimeError as error:
        # The body is well formed, so room_id is a whole number; an unknown room answers first.
        if not await run_in_threadpool(db.room_exists, body["room_id"]):
            raise HTTPException(status_code=404, detail=ROOM_NOT_FOUND) from None
        raise HTTPException(status_code=422, detail=error.message) from None
    except bookings.BookingInputError as error:
        raise HTTPException(status_code=422, detail=error.message) from None
    try:
        return await run_in_threadpool(db.create_booking, room_id, user_name, start, end)
    except db.RoomNotFound:
        raise HTTPException(status_code=404, detail=ROOM_NOT_FOUND) from None
    except db.BookingOverlap:
        raise HTTPException(status_code=409, detail=ALREADY_BOOKED) from None


# Declared before the {booking_id} route so "mine" is never read as an id.
@app.get("/api/bookings/mine")
async def list_my_bookings(x_user: str | None = Header(default=None)):
    """The caller's bookings that have not ended, earliest first (BR6.1-BR6.5)."""
    user_name = _caller(x_user)
    return await run_in_threadpool(db.list_bookings_for, user_name, now())


@app.delete("/api/bookings/{booking_id}", status_code=204)
async def cancel_booking(booking_id: str, x_user: str | None = Header(default=None)):
    """Checks in the rules.md order: name (400), id (404), then in one write transaction:
    unknown (404), someone else's (403), started (409), else deleted (204)."""
    user_name = _caller(x_user)
    try:
        # booking_id is read as text, so FastAPI never answers 422 for it (BR7.2, S3.3).
        number = bookings.booking_id(booking_id)
    except bookings.BookingIdInvalid:
        raise HTTPException(status_code=404, detail=BOOKING_NOT_FOUND) from None
    try:
        await run_in_threadpool(db.cancel_booking, number, user_name, now())
    except db.BookingNotFound:
        raise HTTPException(status_code=404, detail=BOOKING_NOT_FOUND) from None
    except db.NotYourBooking:
        raise HTTPException(status_code=403, detail=NOT_YOURS) from None
    except db.BookingStarted:
        raise HTTPException(status_code=409, detail=ALREADY_STARTED) from None
    return Response(status_code=204)
