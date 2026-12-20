import { useEffect, useState } from "react";
import { getJson } from "../api.js";
import BookingForm from "../components/BookingForm.jsx";

function BookContent({ status, rooms }) {
  if (status === "loading") {
    return <p className="message">Loading rooms...</p>;
  }
  if (status === "error") {
    return (
      <p className="message message-error" role="alert">
        Could not load rooms.
      </p>
    );
  }
  if (rooms.length === 0) {
    return (
      <p className="message">
        <span>There are no rooms yet.</span> <a href="/">Rooms</a>
      </p>
    );
  }
  return <BookingForm rooms={rooms} />;
}

// M3: load the rooms, then the booking form (US2.1-US2.3).
export default function BookPage() {
  const [status, setStatus] = useState("loading");
  const [rooms, setRooms] = useState([]);

  useEffect(() => {
    let active = true;
    getJson("/api/rooms")
      .then((list) => {
        if (!active) return;
        setRooms(list);
        setStatus("loaded");
      })
      .catch(() => {
        if (active) setStatus("error");
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="page">
      <h1 tabIndex={-1}>Book a room</h1>
      <p className="page-subtitle">Pick a room, a day and a time.</p>
      <BookContent status={status} rooms={rooms} />
    </main>
  );
}
