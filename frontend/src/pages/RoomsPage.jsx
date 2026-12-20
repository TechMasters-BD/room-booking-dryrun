import { useEffect, useState } from "react";
import { getJson } from "../api.js";
import RoomForm from "../components/RoomForm.jsx";

function byName(a, b) {
  const left = a.name.toLowerCase();
  const right = b.name.toLowerCase();
  return left < right ? -1 : left > right ? 1 : 0;
}

function RoomList({ status, rooms }) {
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
    return <p className="message">No rooms yet. Add the first one below.</p>;
  }
  return (
    <table className="room-table" data-testid="room-table">
      <thead>
        <tr>
          <th scope="col">Name</th>
          <th scope="col">Capacity</th>
        </tr>
      </thead>
      <tbody>
        {rooms.map((room) => (
          <tr key={room.id}>
            <td>{room.name}</td>
            <td>{room.capacity}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// M2: the list of rooms (US1.2) and the form to add one (US1.1).
export default function RoomsPage() {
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

  function addRoom(room) {
    setRooms((current) => [...current, room].sort(byName));
  }

  return (
    <main className="page">
      <h1>Rooms</h1>
      <p className="page-subtitle">Every room in the office.</p>
      <RoomList status={status} rooms={rooms} />
      <RoomForm onCreated={addRoom} />
    </main>
  );
}
