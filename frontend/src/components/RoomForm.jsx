import { useRef, useState } from "react";
import { postJson } from "../api.js";

function capacityValue(text) {
  // Send what was typed; the API decides whether it is a whole number from 1 to 1000.
  return text.trim() === "" ? null : Number(text);
}

// Creates a room (US1.1). On success: onCreated(room), message, form cleared.
// On error: the API detail in the alert region, inputs kept (BR1.7).
export default function RoomForm({ onCreated }) {
  const [name, setName] = useState("");
  const [capacity, setCapacity] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [message, setMessage] = useState(null);
  const nameInput = useRef(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setIsSending(true);
    setMessage(null);
    try {
      const room = await postJson("/api/rooms", { name, capacity: capacityValue(capacity) });
      onCreated(room);
      setName("");
      setCapacity("");
      setMessage({ kind: "success", text: `Room ${room.name} added.` });
      nameInput.current?.focus();
    } catch (error) {
      setMessage({ kind: "error", text: error.message });
    } finally {
      setIsSending(false);
    }
  }

  return (
    <section className="room-form-section" aria-labelledby="add-room-heading">
      <h2 id="add-room-heading">Add a room</h2>
      <form className="room-form" onSubmit={handleSubmit} data-testid="room-form">
        <div className="field">
          <label htmlFor="room-name">Name</label>
          <input
            id="room-name"
            ref={nameInput}
            type="text"
            value={name}
            onChange={(event) => setName(event.target.value)}
            data-testid="room-form-name-input"
          />
        </div>
        <div className="field">
          <label htmlFor="room-capacity">Capacity</label>
          <input
            id="room-capacity"
            type="number"
            min="1"
            step="1"
            value={capacity}
            onChange={(event) => setCapacity(event.target.value)}
            data-testid="room-form-capacity-input"
          />
        </div>
        <button type="submit" disabled={isSending} data-testid="room-form-submit-button">
          {isSending ? "Adding..." : "Add room"}
        </button>
      </form>
      {message?.kind === "success" && (
        <p className="message message-success" role="status">
          {message.text}
        </p>
      )}
      {message?.kind === "error" && (
        <p className="message message-error" role="alert">
          <span aria-hidden="true">! </span>
          {message.text}
        </p>
      )}
    </section>
  );
}
