import { useEffect, useRef, useState } from "react";
import { createBooking } from "../api.js";
import {
  QUARTER_HOURS,
  apiTime,
  bookedMessage,
  dateText,
  defaultTimes,
  oneHourAfter,
  timeText,
} from "../times.js";

// M3 form (US2.1-US2.3). The end follows the start (one hour later) until Sam edits it.
// The API checks every rule; this form only offers valid-looking choices and shows the answer.
export default function BookingForm({ rooms, initialRoomId, onBooked }) {
  const [roomId, setRoomId] = useState(String(initialRoomId ?? rooms[0].id));
  const [times, setTimes] = useState(defaultTimes);
  const [endDateEdited, setEndDateEdited] = useState(false);
  const [endTimeEdited, setEndTimeEdited] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [message, setMessage] = useState(null);
  const bookingsLink = useRef(null);

  useEffect(() => {
    if (message?.kind === "success") bookingsLink.current?.focus();
  }, [message]);

  function changeStart(field, value) {
    setTimes((current) => {
      const next = { ...current, [field]: value };
      const end = oneHourAfter(next.startDate, next.startTime);
      if (end && !endDateEdited) next.endDate = dateText(end);
      if (end && !endTimeEdited) next.endTime = timeText(end);
      return next;
    });
  }

  function changeEnd(field, value) {
    if (field === "endDate") setEndDateEdited(true);
    if (field === "endTime") setEndTimeEdited(true);
    setTimes((current) => ({ ...current, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSending(true);
    setMessage(null);
    try {
      const booking = await createBooking({
        room_id: Number(roomId),
        start: apiTime(times.startDate, times.startTime),
        end: apiTime(times.endDate, times.endTime),
      });
      setMessage({ kind: "success", text: bookedMessage(booking) });
      onBooked?.(booking);
    } catch (error) {
      setMessage({ kind: "error", text: error.message });
    } finally {
      setIsSending(false);
    }
  }

  return (
    <>
      <form className="booking-form" onSubmit={handleSubmit} data-testid="booking-form">
        <div className="field">
          <label htmlFor="booking-room">Room</label>
          <select
            id="booking-room"
            value={roomId}
            onChange={(event) => setRoomId(event.target.value)}
            data-testid="booking-form-room-select"
          >
            {rooms.map((room) => (
              <option key={room.id} value={String(room.id)}>
                {`${room.name} (${room.capacity})`}
              </option>
            ))}
          </select>
        </div>
        <fieldset className="date-time" aria-describedby="booking-hint">
          <legend>Start</legend>
          <div className="field">
            <label htmlFor="booking-start-date">Start date</label>
            <input
              id="booking-start-date"
              type="date"
              value={times.startDate}
              onChange={(event) => changeStart("startDate", event.target.value)}
              data-testid="booking-form-start-date-input"
            />
          </div>
          <div className="field">
            <label htmlFor="booking-start-time">Start time</label>
            <select
              id="booking-start-time"
              value={times.startTime}
              onChange={(event) => changeStart("startTime", event.target.value)}
              data-testid="booking-form-start-time-select"
            >
              {QUARTER_HOURS.map((time) => (
                <option key={time} value={time}>
                  {time}
                </option>
              ))}
            </select>
          </div>
        </fieldset>
        <fieldset className="date-time" aria-describedby="booking-hint">
          <legend>End</legend>
          <div className="field">
            <label htmlFor="booking-end-date">End date</label>
            <input
              id="booking-end-date"
              type="date"
              value={times.endDate}
              onChange={(event) => changeEnd("endDate", event.target.value)}
              data-testid="booking-form-end-date-input"
            />
          </div>
          <div className="field">
            <label htmlFor="booking-end-time">End time</label>
            <select
              id="booking-end-time"
              value={times.endTime}
              onChange={(event) => changeEnd("endTime", event.target.value)}
              data-testid="booking-form-end-time-select"
            >
              {QUARTER_HOURS.map((time) => (
                <option key={time} value={time}>
                  {time}
                </option>
              ))}
            </select>
          </div>
        </fieldset>
        <p id="booking-hint" className="hint">
          Times are on the quarter hour. A booking can last up to 2 hours and can run past
          midnight.
        </p>
        <button type="submit" disabled={isSending} data-testid="booking-form-submit-button">
          {isSending ? "Booking..." : "Book"}
        </button>
      </form>
      {message?.kind === "success" && (
        <p className="message message-success" role="status">
          {message.text}{" "}
          <a href="/my-bookings" ref={bookingsLink}>
            My bookings
          </a>
        </p>
      )}
      {message?.kind === "error" && (
        <p className="message message-error" role="alert">
          <span aria-hidden="true">! </span>
          {message.text}
        </p>
      )}
    </>
  );
}
