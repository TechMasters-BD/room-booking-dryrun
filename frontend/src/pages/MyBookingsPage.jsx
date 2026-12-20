import { useEffect, useRef, useState } from "react";
import { cancelBooking, listMyBookings } from "../api.js";
import BookingRow from "../components/BookingRow.jsx";

const CANCELLED = "Booking cancelled.";

// "2026-12-21T10:00:00" read as local office time (no zone), like the API stores it.
function localTime(value) {
  const [date, time] = value.split("T");
  const [year, month, day] = date.split("-").map(Number);
  const [hours, minutes, seconds] = time.split(":").map(Number);
  return new Date(year, month - 1, day, hours, minutes, seconds || 0);
}

function byStart(a, b) {
  return a.start < b.start ? -1 : a.start > b.start ? 1 : a.id - b.id;
}

// The browser clock only picks the button (BR8.3); the API decides whether a cancel works.
function hasStarted(booking) {
  return localTime(booking.start) <= new Date();
}

function Message({ message }) {
  if (!message) return null;
  const isSuccess = message.kind === "success";
  return (
    <p
      className={`message ${isSuccess ? "message-success" : "message-error"}`}
      role={isSuccess ? "status" : "alert"}
    >
      {!isSuccess && <span aria-hidden="true">! </span>}
      {message.text}
    </p>
  );
}

function BookingTable({ bookings, rowProps }) {
  return (
    <table className="booking-table" data-testid="booking-table">
      <thead>
        <tr>
          <th scope="col">Room</th>
          <th scope="col">Start</th>
          <th scope="col">End</th>
          <th scope="col">
            <span className="visually-hidden">Actions</span>
          </th>
        </tr>
      </thead>
      <tbody>
        {bookings.map((booking) => (
          <BookingRow key={booking.id} booking={booking} {...rowProps(booking)} />
        ))}
      </tbody>
    </table>
  );
}

function useMyBookings() {
  const [status, setStatus] = useState("loading");
  const [loadError, setLoadError] = useState("");
  const [bookings, setBookings] = useState([]);

  useEffect(() => {
    let active = true;
    listMyBookings()
      .then((list) => {
        if (!active) return;
        setBookings([...list].sort(byStart));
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

  return { status, loadError, bookings, setBookings };
}

// M4 (US3.1, US3.2): the person's bookings that have not ended, with an inline cancel.
export default function MyBookingsPage() {
  const { status, loadError, bookings, setBookings } = useMyBookings();
  const [confirmingId, setConfirmingId] = useState(null);
  const [cancellingId, setCancellingId] = useState(null);
  const [rowErrors, setRowErrors] = useState({});
  const [startedIds, setStartedIds] = useState(() => new Set());
  const [message, setMessage] = useState(null);
  const heading = useRef(null);

  useEffect(() => {
    if (message?.kind === "success") heading.current?.focus();
  }, [message]);

  function askToCancel(id) {
    // A new action clears the previous message (interaction spec).
    setMessage(null);
    setRowErrors({});
    setConfirmingId(id);
  }

  function removeRow(id) {
    setBookings((current) => current.filter((booking) => booking.id !== id));
  }

  function refused(id, error) {
    if (error.status === 404) {
      removeRow(id);
      setMessage({ kind: "error", text: error.message });
      return;
    }
    if (error.status === 409) {
      setStartedIds((current) => new Set(current).add(id));
    }
    setRowErrors({ [id]: error.message });
  }

  async function confirmCancel(id) {
    setCancellingId(id);
    try {
      await cancelBooking(id);
      removeRow(id);
      setMessage({ kind: "success", text: CANCELLED });
    } catch (error) {
      refused(id, error);
    } finally {
      setCancellingId(null);
      setConfirmingId(null);
    }
  }

  function rowProps(booking) {
    return {
      inProgress: startedIds.has(booking.id) || hasStarted(booking),
      confirming: confirmingId === booking.id,
      cancelling: cancellingId === booking.id,
      error: rowErrors[booking.id] ?? null,
      onCancel: askToCancel,
      onKeep: () => setConfirmingId(null),
      onConfirm: confirmCancel,
    };
  }

  let content;
  if (status === "loading") {
    content = <p className="message">Loading your bookings...</p>;
  } else if (status === "error") {
    content = <Message message={{ kind: "error", text: loadError }} />;
  } else if (bookings.length === 0) {
    content = (
      <p className="message">
        <span>You have no bookings yet.</span> <a href="/book">Book</a>
      </p>
    );
  } else {
    content = <BookingTable bookings={bookings} rowProps={rowProps} />;
  }

  return (
    <main className="page">
      <h1 ref={heading} tabIndex={-1}>
        My bookings
      </h1>
      <p className="page-subtitle">The bookings you have made under your name.</p>
      <Message message={message} />
      {content}
    </main>
  );
}
