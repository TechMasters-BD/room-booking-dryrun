// Date and time helpers shared by the Book page (BookingForm) and the Find a room page
// (RoomFinder). Times are local office time with no zone, like the API's.

export const pad = (number) => String(number).padStart(2, "0");

// "00:00", "00:15", ... "23:45": only quarter hours can be picked (BR4.5, BR5.3).
export const QUARTER_HOURS = Array.from(
  { length: 96 },
  (_, index) => `${pad(Math.floor(index / 4))}:${pad((index % 4) * 15)}`,
);

export function dateText(moment) {
  return `${moment.getFullYear()}-${pad(moment.getMonth() + 1)}-${pad(moment.getDate())}`;
}

export function timeText(moment) {
  return `${pad(moment.getHours())}:${pad(moment.getMinutes())}`;
}

// The first quarter hour after now, so the default start is never in the past.
export function nextQuarterHour(now) {
  const moment = new Date(now);
  moment.setSeconds(0, 0);
  moment.setMinutes(Math.floor(moment.getMinutes() / 15) * 15 + 15);
  return moment;
}

// One hour after the given local date and time, or null while the date is incomplete.
export function oneHourAfter(date, time) {
  const [year, month, day] = date.split("-").map(Number);
  const [hours, minutes] = time.split(":").map(Number);
  if (!year || !month || !day) return null;
  return new Date(year, month - 1, day, hours + 1, minutes);
}

// "2026-12-21T10:00:00" -> "2026-12-21 10:00"
export function shownTime(value) {
  return value.slice(0, 16).replace("T", " ");
}

// "Booked Atlas, 2026-12-21 10:00 to 11:00." (the end date is shown only when it differs)
export function bookedMessage(booking) {
  const start = shownTime(booking.start);
  const end = shownTime(booking.end);
  const sameDay = start.slice(0, 10) === end.slice(0, 10);
  return `Booked ${booking.room_name}, ${start} to ${sameDay ? end.slice(11) : end}.`;
}

// Start at the next quarter hour, end one hour later.
export function defaultTimes() {
  const start = nextQuarterHour(new Date());
  const end = oneHourAfter(dateText(start), timeText(start));
  return {
    startDate: dateText(start),
    startTime: timeText(start),
    endDate: dateText(end),
    endTime: timeText(end),
  };
}

// The API form "YYYY-MM-DDTHH:MM:00" from a date and a time control.
export function apiTime(date, time) {
  return `${date}T${time}:00`;
}
