import { useEffect, useState } from "react";
import { getDay, getJson } from "../api.js";
import DaySlots from "../components/DaySlots.jsx";
import { dateText } from "../times.js";

function useRooms() {
  const [status, setStatus] = useState("loading");
  const [rooms, setRooms] = useState([]);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    let active = true;
    getJson("/api/rooms")
      .then((list) => {
        if (!active) return;
        setRooms(list);
        setStatus("loaded");
      })
      .catch((error) => {
        if (!active) return;
        setLoadError(error.message);
        setStatus("error");
      });
    return () => {
      active = false;
    };
  }, []);

  return { status, rooms, loadError };
}

// M5 (US4.1): pick a room and a date, then Show lists the day's free and booked slots.
// Needs no name (Q3 = A), so no call here sends X-User unless one happens to be stored.
export default function DayPage() {
  const { status: roomsStatus, rooms, loadError } = useRooms();
  const [chosenRoomId, setChosenRoomId] = useState("");
  const [date, setDate] = useState(() => dateText(new Date()));
  const [day, setDay] = useState({ status: "idle", slots: [] });
  const [dayError, setDayError] = useState("");

  const roomId = chosenRoomId || (rooms.length > 0 ? String(rooms[0].id) : "");
  const isLoadingDay = day.status === "loading";
  const canShow = roomsStatus === "loaded" && roomId !== "" && !isLoadingDay;
  const error = roomsStatus === "error" ? loadError : dayError;

  async function handleShow(event) {
    event.preventDefault();
    setDayError("");
    setDay({ status: "loading", slots: [] });
    try {
      const slots = await getDay(roomId, date);
      setDay({ status: "shown", slots });
    } catch (failure) {
      setDay({ status: "idle", slots: [] });
      setDayError(failure.message);
    }
  }

  return (
    <main className="page">
      <h1 tabIndex={-1}>Room day</h1>
      <form className="day-form" onSubmit={handleShow} data-testid="day-form">
        <div className="field">
          <label htmlFor="day-room">Room</label>
          <select
            id="day-room"
            value={roomId}
            disabled={roomsStatus !== "loaded" || rooms.length === 0}
            onChange={(event) => setChosenRoomId(event.target.value)}
            data-testid="day-form-room-select"
          >
            {rooms.map((room) => (
              <option key={room.id} value={String(room.id)}>
                {room.name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="day-date">Date</label>
          <input
            id="day-date"
            type="date"
            value={date}
            onChange={(event) => setDate(event.target.value)}
            data-testid="day-form-date-input"
          />
        </div>
        <button type="submit" disabled={!canShow} data-testid="day-form-show-button">
          {isLoadingDay ? "Loading..." : "Show"}
        </button>
      </form>
      {roomsStatus === "loaded" && rooms.length === 0 && (
        <p className="message">
          <span>No rooms yet.</span> <a href="/">Rooms</a>
        </p>
      )}
      {error && (
        <p className="message message-error" role="alert">
          <span aria-hidden="true">! </span>
          {error}
        </p>
      )}
      {isLoadingDay && <p className="message">Loading the day...</p>}
      {day.status === "shown" && <DaySlots slots={day.slots} />}
    </main>
  );
}
