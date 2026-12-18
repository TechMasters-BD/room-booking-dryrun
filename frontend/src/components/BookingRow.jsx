import { useEffect, useRef } from "react";

// "2026-12-21T10:00:00" -> "2026-12-21 10:00"
export function shownTime(value) {
  return value.slice(0, 16).replace("T", " ");
}

function Actions({ booking, inProgress, confirming, cancelling, onCancel, onKeep, onConfirm, refs }) {
  if (inProgress) {
    return <span className="booking-state">In progress</span>;
  }
  if (confirming) {
    return (
      <span className="booking-confirm">
        <span>Cancel this booking?</span>
        <button
          type="button"
          onClick={() => onConfirm(booking.id)}
          disabled={cancelling}
          data-testid="booking-row-confirm-button"
        >
          {cancelling ? "Cancelling..." : "Yes, cancel"}
        </button>
        <button
          type="button"
          className="secondary-button"
          ref={refs.no}
          onClick={onKeep}
          disabled={cancelling}
          data-testid="booking-row-keep-button"
        >
          No
        </button>
      </span>
    );
  }
  return (
    <button
      type="button"
      className="secondary-button"
      ref={refs.cancel}
      onClick={() => onCancel(booking.id)}
      aria-label={`Cancel booking: ${booking.room_name}, ${shownTime(booking.start)}`}
      data-testid="booking-row-cancel-button"
    >
      Cancel
    </button>
  );
}

// One of the person's bookings (M4, US3.2) with the inline "Cancel this booking?" confirm.
// The page decides which row confirms (one at a time) and whether a row is in progress.
export default function BookingRow({
  booking,
  inProgress = false,
  confirming = false,
  cancelling = false,
  error = null,
  onCancel,
  onKeep,
  onConfirm,
}) {
  const refs = { cancel: useRef(null), no: useRef(null) };
  // Set by No or Escape, so focus goes back to this row's Cancel (not when another row asks).
  const returnFocus = useRef(false);

  useEffect(() => {
    if (confirming) {
      refs.no.current?.focus();
    } else if (returnFocus.current) {
      returnFocus.current = false;
      refs.cancel.current?.focus();
    }
    // The refs never change; only `confirming` moves the focus.
  }, [confirming]);

  function keep() {
    returnFocus.current = true;
    onKeep();
  }

  function closeOnEscape(event) {
    if (confirming && !cancelling && event.key === "Escape") keep();
  }

  return (
    <tr className="booking-row" onKeyDown={closeOnEscape} data-testid="booking-row">
      <td>{booking.room_name}</td>
      <td>{shownTime(booking.start)}</td>
      <td>{shownTime(booking.end)}</td>
      <td className="booking-actions">
        <Actions
          booking={booking}
          inProgress={inProgress}
          confirming={confirming}
          cancelling={cancelling}
          onCancel={onCancel}
          onKeep={keep}
          onConfirm={onConfirm}
          refs={refs}
        />
        {error && (
          <p className="message message-error row-error" role="alert">
            <span aria-hidden="true">! </span>
            {error}
          </p>
        )}
      </td>
    </tr>
  );
}
