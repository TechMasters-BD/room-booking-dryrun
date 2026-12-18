// M5 slot list (US4.1): one row per slot from GET /api/rooms/{id}/day, "HH:MM - HH:MM" and
// "Free" or "Booked" in words (never colour alone). Slots never carry a name (BR9.8).

const STATUS_WORDS = { free: "Free", booked: "Booked" };

// "2026-12-21T10:00:00" -> "10:00". A slot ending at 00:00 ends at the day end: "24:00".
function clock(value, isEnd) {
  const time = value.slice(11, 16);
  return isEnd && time === "00:00" ? "24:00" : time;
}

export default function DaySlots({ slots }) {
  if (slots.length === 1 && slots[0].status === "free") {
    return <p className="message">Free all day (00:00 - 24:00)</p>;
  }
  return (
    <ul className="day-slots" data-testid="day-slots">
      {slots.map((slot) => (
        <li key={slot.start} className={`day-slot day-slot-${slot.status}`}>
          <span className="day-slot-time">
            {`${clock(slot.start, false)} - ${clock(slot.end, true)}`}
          </span>{" "}
          <span className="day-slot-status">{STATUS_WORDS[slot.status] ?? slot.status}</span>
        </li>
      ))}
    </ul>
  );
}
