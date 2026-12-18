import { useState } from "react";
import { createBooking, findRooms } from "../api.js";
import {
  QUARTER_HOURS,
  apiTime,
  bookedMessage,
  dateText,
  defaultTimes,
  oneHourAfter,
  timeText,
} from "../times.js";

const IDLE = { status: "idle", rooms: [], people: "", start: "", end: "" };

function TimeSelect({ id, label, value, onChange }) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select
        id={id}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        data-testid={`${id}-select`}
      >
        {QUARTER_HOURS.map((time) => (
          <option key={time} value={time}>
            {time}
          </option>
        ))}
      </select>
    </div>
  );
}

function DateInput({ id, label, value, onChange }) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        type="date"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        data-testid={`${id}-input`}
      />
    </div>
  );
}

function Message({ message }) {
  if (!message) return null;
  if (message.kind === "success") {
    return (
      <p className="message message-success" role="status">
        {message.text} <a href="/my-bookings">My bookings</a>
      </p>
    );
  }
  return (
    <p className="message message-error" role="alert">
      <span aria-hidden="true">! </span>
      {message.text}
    </p>
  );
}

// M6 (US4.2): People and the Book page's date and time controls; Find lists the rooms that
// fit and are free; "Book this room" books it straight away for the searched times (Q2 = A).
// The API checks every rule and the database guard decides the booking (BR10.6).
export default function RoomFinder() {
  const [people, setPeople] = useState("");
  const [times, setTimes] = useState(defaultTimes);
  const [endDateEdited, setEndDateEdited] = useState(false);
  const [endTimeEdited, setEndTimeEdited] = useState(false);
  const [search, setSearch] = useState(IDLE);
  const [bookingRoomId, setBookingRoomId] = useState(null);
  const [message, setMessage] = useState(null);

  // Any change to the search makes the old answer stale: clear it and its messages.
  function clearResults() {
    setSearch(IDLE);
    setMessage(null);
  }

  function changePeople(value) {
    setPeople(value);
    clearResults();
  }

  function changeStart(field, value) {
    setTimes((current) => {
      const next = { ...current, [field]: value };
      const end = oneHourAfter(next.startDate, next.startTime);
      if (end && !endDateEdited) next.endDate = dateText(end);
      if (end && !endTimeEdited) next.endTime = timeText(end);
      return next;
    });
    clearResults();
  }

  function changeEnd(field, value) {
    if (field === "endDate") setEndDateEdited(true);
    if (field === "endTime") setEndTimeEdited(true);
    setTimes((current) => ({ ...current, [field]: value }));
    clearResults();
  }

  async function handleFind(event) {
    event.preventDefault();
    const asked = {
      people: people.trim(),
      start: apiTime(times.startDate, times.startTime),
      end: apiTime(times.endDate, times.endTime),
    };
    setMessage(null);
    setSearch({ ...asked, status: "finding", rooms: [] });
    try {
      const rooms = await findRooms(asked.people, asked.start, asked.end);
      setSearch({ ...asked, status: "found", rooms });
    } catch (error) {
      setSearch(IDLE);
      setMessage({ kind: "error", text: error.message });
    }
  }

  function removeRoom(roomId) {
    setSearch((current) => ({
      ...current,
      rooms: current.rooms.filter((room) => room.id !== roomId),
    }));
  }

  async function bookRoom(room) {
    setBookingRoomId(room.id);
    setMessage(null);
    try {
      const booking = await createBooking({
        room_id: room.id,
        start: search.start,
        end: search.end,
      });
      removeRoom(room.id);
      setMessage({ kind: "success", text: bookedMessage(booking) });
    } catch (error) {
      // 409: someone booked it first, so it is no longer free for this time.
      if (error.status === 409) removeRoom(room.id);
      setMessage({ kind: "error", text: error.message });
    } finally {
      setBookingRoomId(null);
    }
  }

  const isFinding = search.status === "finding";

  return (
    <>
      <form className="booking-form" onSubmit={handleFind} data-testid="room-finder-form">
        <div className="field">
          <label htmlFor="find-people">People</label>
          <input
            id="find-people"
            type="number"
            min="1"
            step="1"
            value={people}
            onChange={(event) => changePeople(event.target.value)}
            data-testid="room-finder-people-input"
          />
        </div>
        <fieldset className="date-time">
          <legend>Start</legend>
          <DateInput
            id="find-start-date"
            label="Start date"
            value={times.startDate}
            onChange={(value) => changeStart("startDate", value)}
          />
          <TimeSelect
            id="find-start-time"
            label="Start time"
            value={times.startTime}
            onChange={(value) => changeStart("startTime", value)}
          />
        </fieldset>
        <fieldset className="date-time">
          <legend>End</legend>
          <DateInput
            id="find-end-date"
            label="End date"
            value={times.endDate}
            onChange={(value) => changeEnd("endDate", value)}
          />
          <TimeSelect
            id="find-end-time"
            label="End time"
            value={times.endTime}
            onChange={(value) => changeEnd("endTime", value)}
          />
        </fieldset>
        <button type="submit" disabled={isFinding} data-testid="room-finder-find-button">
          {isFinding ? "Finding..." : "Find"}
        </button>
      </form>
      <Message message={message} />
      {isFinding && <p className="message">Finding rooms...</p>}
      {search.status === "found" && search.rooms.length === 0 && !message && (
        <p className="message">{`No room is free for ${search.people} people at that time.`}</p>
      )}
      <ul className="finder-results" data-testid="room-finder-results">
        {search.rooms.map((room) => (
          <li key={room.id} className="finder-row">
            <span className="finder-room" id={`finder-room-${room.id}`}>
              {room.name}
            </span>{" "}
            <span className="finder-seats">{`${room.capacity} seats`}</span>{" "}
            <button
              type="button"
              className="secondary-button"
              disabled={bookingRoomId !== null}
              aria-describedby={`finder-room-${room.id}`}
              onClick={() => bookRoom(room)}
              data-testid={`room-finder-book-button-${room.id}`}
            >
              {bookingRoomId === room.id ? "Booking..." : "Book this room"}
            </button>
          </li>
        ))}
      </ul>
    </>
  );
}
